// Mock the T3 v0.1.15 contract; real-server smoke testing is separate.
import { readFileSync } from "node:fs";
import { test } from "node:test";
import assert from "node:assert/strict";
import vm from "node:vm";

const source = readFileSync(new URL("../implement-work-item.ts", import.meta.url), "utf8")
  .replace(/^import .*;\n/gm, "");
const op = f => (function* () { return yield f; })();
async function run(gen) {
  let next = gen.next();
  while (!next.done) {
    try { next = gen.next(await (typeof next.value === "function" ? next.value() : next.value)); }
    catch (e) { next = gen.throw(e); }
  }
  return next.value;
}
function setup() {
  const data = new Map(), history = [], defs = [], started = [], agentCalls = [], comments = [], commands = [];
  const repo = "test/repo", n = 42, url = `https://github.com/${repo}/issues/${n}`;
  const project = "/mock", reg = { project, repo, boardId: "board", baseBranch: "main" };
  const statuses = new Map([[n, "Ready"]]), depMap = new Map(), bodies = new Map(), types = new Map(), priorities = new Map(), parents = new Map(), authors = new Map(), editors = new Map();
  let failProperty = "", editDuringSync = false;
  const delays = [], staleDeps = new Map(), staleBodies = new Map();
  let dependencyLag = 0, bodyLag = 0;
  let failStart = false, failAgent = false, failMutation = false, failReadBack = false, failDeps = false;
  const issue = number => ({
    id: "issue" + number, number, state: "OPEN", body: bodies.get(number) ?? "",
    author: { login: authors.get(number) ?? "truong51972" }, editor: editors.has(number) ? { login: editors.get(number) } : null,
    lastEditedAt: editors.has(number) ? "now" : null, repository: { nameWithOwner: repo },
    subIssues: { totalCount: [...parents.values()].filter(id => id === "issue" + number).length },
    issueType: types.get(number) ?? null, parent: parents.has(number) ? { id: parents.get(number) } : null,
  });
  const item = number => ({
    id: "item" + number, isArchived: false, fieldValueByName: { name: statuses.get(number) },
    content: issue(number),
    project: { id: "board", closed: false },
  });
  let agentValue = { outcome: "review-ready", summary: "Agent report posted" }, pendingAgent, agentStatus;
  const option = value => value === undefined ? { none: true } : { value };
  const store = {
    entry: key => ({
      get: op(() => option(data.get(key))),
      set: value => op(() => { data.set(key, value); }),
      delete: op(() => { data.delete(key); }),
      update: fn => op(() => {
        const value = fn(option(data.get(key)));
        if (value === undefined) data.delete(key); else data.set(key, value);
        return option(value);
      }),
    }),
    entries: prefix => op(() => [...data].filter(([key]) => key.startsWith(prefix)).map(([key, value]) => ({ key, value }))),
  };
  const Schema = new Proxy({ Struct: fields => fields, Literal: (...values) => values }, {
    get: (target, key) => target[key] ?? (() => ({})),
  });
  const Effect = { gen: f => f(), fn: f => f, tryPromise: ({ try: fn, catch: recover }) => op(async () => {
    try { return await fn(); } catch (e) { throw recover(e); }
  }) };
  const step = (name, opts, effect) => op(() => run(effect));
  step.try = (name, opts, effect) => op(async () => {
    try { return { outcome: "done", value: await run(effect) }; }
    catch (e) { return { outcome: "failed", reason: e.message }; }
  });
  const T3 = {
    workflow: (name, opts, body) => { const def = { name, opts, body }; defs.push(def); return def; },
    step, store, every: interval => ({ interval }),
    subject: () => op(() => {}), title: () => op(() => {}),
    skip: reason => op(() => { throw Error("SKIP: " + reason); }),
    stop: reason => op(() => { throw Error("STOP: " + reason); }),
    runs: filters => op(() => {
      for (const key of Object.keys(filters)) assert.ok(["workflow", "subject", "status"].includes(key));
      return history.filter(r => (!filters.workflow || filters.workflow === r.workflow)
        && (!filters.subject || filters.subject === r.subject)
        && (!filters.status || filters.status === r.status)).slice(0, 500);
    }),
    start: (def, payload, opts) => op(() => {
      const existing = history.find(r => r.workflow === def.name && r.key === opts.key);
      if (existing) return { runId: existing.id };
      const id = "run" + (started.length + 1);
      started.push({ id, payload, ...opts });
      history.unshift({ id, workflow: def.name, key: opts.key, subject: opts.subject, status: "running" });
      if (failStart) { failStart = false; throw Error("Lost start acknowledgement"); }
      return { runId: id };
    }),
    agent: { try: (name, opts) => op(async () => {
      agentCalls.push({ name, opts, statusAtLaunch: statuses.get(Number(opts.title.split("#").at(-1))) });
      if (failAgent) return { outcome: "failed", reason: "private password=secret" };
      if (pendingAgent) {
        pendingAgent.enter();
        // Model T3 keeping a structured step open across idle turns.
        if (opts.returns && opts.quiet) agentValue = await pendingAgent.result;
      }
      // Reject unsupported submissions rather than letting the mock bypass the native schema.
      if (!opts.returns.outcome.includes(agentValue.outcome) || typeof agentValue.summary !== "string")
        return { outcome: "failed", reason: "Invalid structured result" };
      statuses.set(Number(opts.title.split("#").at(-1)), agentStatus ?? (agentValue.outcome === "blocked" ? "Blocked" : agentValue.outcome === "failed" ? "In Progress" : "In Review"));
      return { outcome: "done", value: agentValue };
    }) },
  };
  const execute = async (file, args, opts) => {
    commands.push({ file, args });
    let value;
    if (file === "git") {
      if (args[0] === "rev-parse") value = args.includes("--show-toplevel") ? opts.cwd : opts.cwd + "/.git";
      else if (args[0] === "remote") value = "https://github.com/test/repo.git";
    } else if (args[0] === "repo") value = { nameWithOwner: repo, defaultBranchRef: { name: "main" } };
    else if (args[0] === "api" && args[1] === "graphql") {
      const query = args.find(x => x.startsWith("query="));
      const pageInfo = { hasNextPage: false, endCursor: null };
      const arg = key => args.find(x => x.startsWith(key + "="))?.slice(key.length + 1);
      if (query.includes("projectsV2")) value = { data: { repository: { projectsV2: {
        pageInfo, nodes: [{ id: "board", closed: false, field: { id: "status", options: [
          { id: "ready", name: "Ready" }, { id: "progress", name: "In Progress" }, { id: "blocked", name: "Blocked" },
        ] } }] } } } };
      else if (query.includes("issueTypes(first:")) {
        value = { data: { repository: { issueTypes: { pageInfo, nodes: [{ id: "task", name: "Task", isEnabled: true }] } } } };
      } else if (query.includes("issue(number:")) {
        const n = Number(/issue\(number: (\d+)\)/.exec(query)[1]);
        value = { data: { repository: { issue: statuses.has(n) ? issue(n) : null } } };
      } else if (query.includes("addBlockedBy(input:")) {
        if (failProperty === "dependency") throw Error("Denied");
        const number = Number(arg("issue").slice(5)), blocker = arg("blocker");
        if (dependencyLag) staleDeps.set(number, { value: [...(depMap.get(number) ?? [])], remaining: dependencyLag });
        depMap.set(number, [...(depMap.get(number) ?? []), { id: blocker, state: "OPEN", stateReason: null }]);
        if (editDuringSync) bodies.set(number, (bodies.get(number) ?? "") + "\nConcurrent edit");
        value = { data: { addBlockedBy: { issue: { id: arg("issue") } } } };
      } else if (query.includes("addSubIssue(input:")) {
        if (failProperty === "parent") throw Error("Denied");
        parents.set(Number(arg("child").slice(5)), arg("parent"));
        value = { data: { addSubIssue: { issue: { id: arg("parent") } } } };
      } else if (query.includes("updateIssue(input:")) {
        const number = Number(arg("issue").slice(5));
        if (arg("type")) {
          if (failProperty === "type") throw Error("Denied");
          types.set(number, { id: arg("type"), name: "Task" });
        } else {
          if (failProperty === "body") throw Error("Denied");
          if (bodyLag) staleBodies.set(number, { value: bodies.get(number), remaining: bodyLag });
          bodies.set(number, arg("body"));
        }
        value = { data: { updateIssue: { issue: { id: arg("issue") } } } };
      } else if (query.includes("field(name: $name)")) {
        value = { data: { node: { field: { id: "priority", options: [{ id: "p0", name: "P0" }, { id: "p1", name: "P1" }] } } } };
      } else if (query.includes("fieldValueByName(name: $name)")) {
        const id = arg("id"), priority = priorities.get(Number(id.slice(4)));
        value = { data: { node: { id, fieldValueByName: priority ? { optionId: priority, name: priority.toUpperCase() } : null } } };
      } else if (query.includes("updateProjectV2ItemFieldValue")) {
        if (failMutation) throw Error("Denied");
        const id = arg("item");
        if (arg("field") === "priority") {
          if (failProperty === "priority") throw Error("Denied");
          priorities.set(Number(id.slice(4)), arg("option"));
        } else {
          assert.equal(arg("field"), "status");
          assert.equal(arg("option"), "progress");
          if (!failReadBack) statuses.set(Number(id.slice(4)), "In Progress");
        }
        value = { data: { updateProjectV2ItemFieldValue: { projectV2Item: { id } } } };
      } else if (query.includes("issueDependenciesSummary")) {
        if (failDeps) throw Error("Dependency access denied");
        const id = arg("id"), number = Number(id.slice(5)), stale = staleDeps.get(number);
        const deps = stale?.remaining > 0 ? (stale.remaining--, stale.value) : depMap.get(number) ?? [];
        value = { data: { node: { id, issueDependenciesSummary: { totalBlockedBy: deps.length },
          blockedBy: { totalCount: deps.length, pageInfo, nodes: deps } } } };
      } else if (query.includes("on Issue { id number state body")) {
        const number = Number(arg("id").slice(5)), node = issue(number), stale = staleBodies.get(number);
        if (stale?.remaining > 0) { stale.remaining--; node.body = stale.value; }
        value = { data: { node } };
      } else if (query.includes("on ProjectV2Item {")) {
        const number = Number(arg("id").slice(4));
        value = { data: { node: item(number) } };
      } else value = { data: { node: { closed: false, items: {
        pageInfo, nodes: [...statuses.keys()].map(item),
      } } } };
    } else if (args[0] === "issue" && args[1] === "view") value = { state: "OPEN" };
    else if (args[0] === "api" && args.includes("--slurp")) value = [comments.map(body => ({ body }))];
    else if (args[0] === "issue" && args[1] === "comment") { comments.push(args.at(-1)); value = ""; }
    if (value === undefined) throw Error("Unexpected command " + args[0]);
    return { stdout: typeof value === "string" ? value : JSON.stringify(value) };
  };
  const ctx = vm.createContext({ T3, Effect, Schema, Option: { isNone: x => !!x.none },
    execFile: () => {}, promisify: () => execute, realpath: async p => p, delay: async ms => { delays.push(ms); }, process, console });
  vm.runInContext(source + '\nCONFIG.projects=["/mock"]; globalThis.api={dispatch,eligibleItems,dependencies,claim,briefFor,fallbackReport,entry,execution,guard,pages,parseBacklogProperties,remainingBody,syncBacklogProperties};', ctx);
  const api = ctx.api;
  const dispatch = api.dispatch;
  api.dispatch = (reg, number, tick) => dispatch(reg, {
    itemId: "item" + number, issueNumber: number, status: statuses.get(number),
    fingerprint: JSON.stringify((depMap.get(number) ?? []).map(d => d.id).sort()),
  }, tick);
  const worker = defs.find(d => d.name === "work-item-agent");
  const dispatcher = defs.find(d => d.name === "work-item-dispatcher");
  const end = id => Object.assign(history.find(r => r.id === id), { status: "stopped", endedAt: "2026-12-11T10:00:00Z" });
  return { api, worker, dispatcher, repo, n, url, reg, data, history, started, agentCalls, comments, commands, end,
    setReady: value => { statuses.clear(); for (const number of value) statuses.set(number, "Ready"); },
    setStatus: (number, status) => statuses.set(number, status), status: number => statuses.get(number),
    setBody: (n, body) => bodies.set(n, body), body: n => bodies.get(n), types, priorities, parents, depMap,
    delays, setLag: (deps, body) => { dependencyLag = deps; bodyLag = body; },
    setAuthor: (n, author) => authors.set(n, author), setEditor: (n, editor) => editors.set(n, editor),
    failProperty: value => { failProperty = value; }, editDuringSync: () => { editDuringSync = true; },
    setDeps: (number, deps) => depMap.set(number, deps), failMutation: () => { failMutation = true; },
    failReadBack: () => { failReadBack = true; }, failDeps: () => { failDeps = true; },
    loseStart: () => { failStart = true; }, failAgent: () => { failAgent = true; },
    setAgentValue: value => { agentValue = value; },
    setAgentStatus: value => { agentStatus = value; },
    holdAgent: () => {
      let enter, submit;
      const entered = new Promise(resolve => { enter = resolve; });
      const result = new Promise(resolve => { submit = resolve; });
      pendingAgent = { enter, result };
      return { entered, submit };
    } };
}

test("version 1 uses new workflow IDs and one agent worker", () => {
  const s = setup();
  assert.equal(s.worker.opts.version, 1);
  assert.equal(s.dispatcher.opts.version, 1);
  assert.equal(s.worker.opts.concurrency, 3);
  assert.equal(s.dispatcher.opts.concurrency, 1);
});

const completed = id => ({ id, state: "CLOSED", stateReason: "COMPLETED" });
const open = id => ({ id, state: "OPEN", stateReason: null });

test("terminal reservation does not require observing a non-Ready tick", async () => {
  const s = setup();
  assert.equal(await run(s.api.dispatch(s.reg, s.n, "tick1")), "started");
  assert.equal(await run(s.api.dispatch(s.reg, s.n, "tick2")), "active");
  const { id, payload } = s.started[0];
  await run(s.worker.body(payload, { id }));
  s.end(id);
  await run(s.worker.opts.onEnd(payload, { id, outcome: "completed" }));
  assert.equal(s.data.has("work-item-dispatch/v1/test/repo/42"), false);
  s.setStatus(s.n, "Ready");
  assert.equal(await run(s.api.dispatch(s.reg, s.n, "tick3")), "started");
  assert.equal(s.started.length, 2);
});

test("lost start response does not launch a competing agent", async () => {
  const s = setup();
  s.loseStart();
  await assert.rejects(run(s.api.dispatch(s.reg, s.n, "tick1")), /Lost start/);
  assert.equal(await run(s.api.dispatch(s.reg, s.n, "tick2")), "active");
  assert.equal(s.started.length, 1);
  const { id, payload } = s.started[0];
  await run(s.worker.body(payload, { id }));
  s.end(id);
  await run(s.worker.opts.onEnd(payload, { id, outcome: "completed" }));
  assert.equal(s.data.has("work-item-dispatch/v1/test/repo/42"), false);
});

test("scan only eligible Ready and dependency-resolved Blocked items", async () => {
  const s = setup();
  s.setReady([42, 43, 44, 45, 46, 47, 48, 49]);
  for (const n of [44,45,46,47]) s.setStatus(n, "Blocked");
  s.setStatus(48, "Backlog");
  s.setDeps(43, [open("a")]);
  s.setDeps(44, [completed("a"), open("b")]);
  s.setDeps(45, [completed("a"), completed("b")]);
  s.setDeps(46, [{ id: "c", state: "CLOSED", stateReason: "NOT_PLANNED" }]);
  s.setDeps(48, [completed("a")]);
  s.setDeps(49, [completed("a")]);
  const result = await run(s.dispatcher.body({}, { id: "tick" }));
  assert.deepEqual(Array.from(result, x => x.issueNumber), [42,45,49]);
});

test("blocked item resumes after all blockers close, without intermediate Ready", async () => {
  const s = setup();
  s.setStatus(s.n, "Blocked");
  s.setDeps(s.n, [completed("a"), open("b")]);
  await assert.rejects(run(s.dispatcher.body({}, { id: "tick1" })), /No actionable/);
  s.setDeps(s.n, [completed("a"), completed("b")]);
  await run(s.dispatcher.body({}, { id: "tick2" }));
  const { id, payload } = s.started[0];
  await run(s.worker.body(payload, { id }));
  assert.equal(s.agentCalls[0].statusAtLaunch, "In Progress");
});

test("same resolved blocker set cannot cause an automatic retry loop", async () => {
  const s = setup();
  s.setStatus(s.n, "Blocked");
  s.setDeps(s.n, [completed("a")]);
  s.setAgentValue({ outcome: "blocked", summary: "Manual recovery required" });
  await run(s.dispatcher.body({}, { id: "tick1" }));
  const { id, payload } = s.started[0];
  await run(s.worker.body(payload, { id }));
  s.end(id);
  await run(s.worker.opts.onEnd(payload, { id, outcome: "completed" }));
  await assert.rejects(run(s.dispatcher.body({}, { id: "tick2" })), /No actionable/);
  s.setDeps(s.n, [completed("a"), completed("b")]);
  await run(s.dispatcher.body({}, { id: "tick3" }));
  assert.equal(s.started.length, 2);
});

test("reopened dependency prevents launch during worker preflight", async () => {
  const s = setup();
  s.setStatus(s.n, "Blocked");
  s.setDeps(s.n, [completed("a")]);
  await run(s.dispatcher.body({}, { id: "tick" }));
  const { id, payload } = s.started[0];
  s.setDeps(s.n, [open("a")]);
  await assert.rejects(run(s.worker.body(payload, { id })), /no longer eligible/);
  assert.equal(s.agentCalls.length, 0);
});

test("missing dependency access fails closed", async () => {
  const s = setup();
  s.failDeps();
  const result = await run(s.dispatcher.body({}, { id: "tick" }));
  assert.match(result[0].error, /Dependency lookup failed/);
  assert.equal(s.started.length, 0);
});

for (const failure of ["failMutation", "failReadBack"]) test(failure + " prevents agent launch", async () => {
  const s = setup();
  await run(s.dispatcher.body({}, { id: "tick" }));
  const { id, payload } = s.started[0];
  s[failure]();
  await assert.rejects(run(s.worker.body(payload, { id })), /In Progress claim failed/);
  assert.equal(s.agentCalls.length, 0);
});

test("active legacy workflow prevents a competing new agent", async () => {
  const s = setup();
  s.history.push({ id: "legacy", workflow: "implement-work-item", subject: s.url, status: "paused" });
  assert.equal(await run(s.api.dispatch(s.reg, s.n, "tick1", true)), "active");
  assert.equal(s.started.length, 0);
});

test("truncated issue history fails closed", async () => {
  const s = setup();
  for (let i = 0; i < 500; i++) s.history.push({ id: String(i), workflow: "work-item-agent", subject: s.url, status: "stopped", endedAt: "now" });
  await assert.rejects(run(s.api.dispatch(s.reg, s.n, "tick")), /truncated/);
  assert.equal(s.started.length, 0);
});

test("worker receives one agent brief with an explicit completion contract in a native worktree", async () => {
  const s = setup();
  await run(s.api.dispatch(s.reg, s.n, "tick"));
  const { id, payload } = s.started[0];
  const result = await run(s.worker.body(payload, { id }));
  assert.equal(result.outcome, "review-ready");
  assert.equal(result.summary, "Agent report posted");
  assert.equal(s.agentCalls.length, 1);
  const { opts } = s.agentCalls[0];
  assert.equal(opts.workspace.type, "worktree");
  assert.equal(opts.workspace.baseRef, "origin/main");
  assert.equal(opts.workspace.startFromOrigin, true);
  assert.equal(opts.interactionMode, "default");
  assert.equal(opts.timeout, "2 hours");
  assert.equal(opts.quiet, "45 minutes");
  assert.deepEqual(Array.from(opts.returns.outcome), ["review-ready", "blocked", "failed"]);
  assert.ok(opts.returns.summary);
  assert.match(opts.brief, /end your turn without submitting the workflow result/);
  assert.match(opts.brief, /pending CI alone is not a blocker/i);
  assert.match(opts.brief, /agentic-sdlc/);
  assert.match(opts.brief, /deployment checks/);
  assert.ok(opts.brief.includes(s.url));
  await run(s.worker.opts.onEnd(payload, { id, outcome: "completed" }));
  assert.equal(s.comments.length, 0);
  assert.equal(s.agentCalls[0].statusAtLaunch, "In Progress");
  assert.ok(s.commands.some(c => c.args.some(a => a.includes("updateProjectV2ItemFieldValue"))));
  assert.ok(!s.commands.some(c => c.args[0] === "push"));
});

test("waiting for CI retains ownership and capacity until the agent submits", async () => {
  const s = setup();
  await run(s.api.dispatch(s.reg, s.n, "tick"));
  const { id, payload } = s.started[0];
  const gate = s.holdAgent();
  let finished = false;
  const workerRun = run(s.worker.body(payload, { id })).then(result => {
    finished = true;
    return result;
  });
  await gate.entered;
  // Simulate T3's active worker while the conversation is idle.
  s.history[0].status = "waiting";
  assert.equal(await run(s.api.dispatch(s.reg, s.n, "manual", true)), "active");
  s.setReady([42, 43, 44, 45]);
  const dispatched = await run(s.dispatcher.body({}, { id: "next-tick" }));
  assert.equal(dispatched.length, 2);
  assert.equal(finished, false);
  assert.ok(s.data.has("work-item-dispatch/v1/execution/" + id));
  gate.submit({ outcome: "review-ready", summary: "CI passed after fix" });
  const result = await workerRun;
  assert.equal(result.outcome, "review-ready");
  assert.equal(result.summary, "CI passed after fix");
  assert.equal(s.agentCalls.length, 1);
  await run(s.worker.opts.onEnd(payload, { id, outcome: "completed" }));
  assert.equal(s.data.has("work-item-dispatch/v1/execution/" + id), false);
});

test("a genuine blocked handoff preserves the submitted outcome", async () => {
  const s = setup();
  s.setAgentValue({ outcome: "blocked", summary: "Missing required authorization" });
  await run(s.api.dispatch(s.reg, s.n, "tick"));
  const { id, payload } = s.started[0];
  const result = await run(s.worker.body(payload, { id }));
  assert.equal(result.outcome, "blocked");
  assert.equal(result.summary, "Missing required authorization");
  await run(s.worker.opts.onEnd(payload, { id, outcome: "completed" }));
  assert.equal(s.comments.length, 0);
});

test("billing blocker without a dependency is accepted and requires manual recovery", async () => {
  const s = setup();
  s.setAgentValue({ outcome: "blocked", summary: "Hosted CI denied by billing limit" });
  await run(s.api.dispatch(s.reg, s.n, "tick"));
  const { id, payload } = s.started[0];
  const result = await run(s.worker.body(payload, { id }));
  assert.equal(result.outcome, "blocked");
  assert.equal(s.status(s.n), "Blocked");
  assert.equal(s.depMap.get(s.n), undefined);
  await run(s.worker.opts.onEnd(payload, { id, outcome: "completed" }));
  s.end(id);
  await assert.rejects(run(s.dispatcher.body({}, { id: "next-tick" })), /SKIP: No actionable Ready or Blocked items/);
  assert.equal(s.started.length, 1);
  assert.equal(s.comments.length, 0);
});

for (const status of ["In Progress", "Blocked"]) test("failed result preserves " + status + " for recovery", async () => {
  const s = setup();
  s.setAgentValue({ outcome: "failed", summary: "Unable to finish validation after investigation" });
  s.setAgentStatus(status);
  await run(s.api.dispatch(s.reg, s.n, "tick"));
  const { id, payload } = s.started[0];
  const result = await run(s.worker.body(payload, { id }));
  assert.equal(result.outcome, "failed");
  assert.equal(s.status(s.n), status);
  await run(s.worker.opts.onEnd(payload, { id, outcome: "completed" }));
  s.end(id);
  await assert.rejects(run(s.dispatcher.body({}, { id: "next-tick" })), /SKIP: No actionable Ready or Blocked items/);
  assert.equal(s.started.length, 1);
  assert.equal(s.comments.length, 0);
  assert.equal(s.data.has("work-item-dispatch/v1/execution/" + id), false);
});

test("blocked submission still requires verified Blocked status", async () => {
  const s = setup();
  s.setAgentValue({ outcome: "blocked", summary: "Permission denied" });
  s.setAgentStatus("In Progress");
  await run(s.api.dispatch(s.reg, s.n, "tick"));
  const { id, payload } = s.started[0];
  await assert.rejects(run(s.worker.body(payload, { id })), /Agent handoff status not verified/);
  assert.equal(s.status(s.n), "In Progress");
});

test("unsupported terminal result is rejected by the schema-aware mock", async () => {
  const s = setup();
  s.setAgentValue({ outcome: "done", summary: "Incorrect result" });
  await run(s.api.dispatch(s.reg, s.n, "tick"));
  const { id, payload } = s.started[0];
  await assert.rejects(run(s.worker.body(payload, { id })), /Agent execution interrupted/);
});

test("worker skips an item that leaves Ready before agent starts", async () => {
  const s = setup();
  await run(s.api.dispatch(s.reg, s.n, "tick"));
  const { id, payload } = s.started[0];
  s.setReady([]);
  await assert.rejects(run(s.worker.body(payload, { id })), /no longer eligible/);
  assert.equal(s.agentCalls.length, 0);
  await run(s.worker.opts.onEnd(payload, { id, outcome: "skipped" }));
  assert.equal(s.comments.length, 0);
});

test("duplicate worker cannot steal the same reservation", async () => {
  const s = setup();
  await run(s.api.dispatch(s.reg, s.n, "tick"));
  const { payload } = s.started[0];
  await assert.rejects(run(s.worker.body(payload, { id: "duplicate" })), /No matching dispatch reservation/);
  assert.equal(s.agentCalls.length, 0);
});

test("agent interruption posts one actionable fallback without secrets or reverting the claim", async () => {
  const s = setup();
  await run(s.api.dispatch(s.reg, s.n, "tick"));
  const { id, payload } = s.started[0];
  s.failAgent();
  await assert.rejects(run(s.worker.body(payload, { id })), /Agent execution interrupted/);
  await run(s.worker.opts.onEnd(payload, { id, outcome: "stopped", reason: "password=secret" }));
  await run(s.worker.opts.onEnd(payload, { id, outcome: "stopped" }));
  assert.equal(s.comments.length, 1);
  assert.match(s.comments[0], /Agent execution/);
  assert.match(s.comments[0], /Next action/);
  assert.match(s.comments[0], /unverified/);
  assert.doesNotMatch(s.comments[0], /password=secret/);
  assert.equal(s.status(s.n), "In Progress");
  assert.equal(s.commands.filter(c => c.args.some(a => a.includes("updateProjectV2ItemFieldValue"))).length, 1);
});

test("dispatcher limits launches to available capacity and hides idle ticks", async () => {
  const s = setup();
  s.setReady([42, 43, 44, 45]);
  s.history.push({ id: "active", workflow: "work-item-agent", status: "paused" });
  const result = await run(s.dispatcher.body({}, { id: "tick" }));
  assert.equal(result.length, 2);
  assert.equal(s.started.length, 2);
  await assert.rejects(run(s.dispatcher.body({}, { id: "tick2" })), /No actionable Ready or Blocked/);
  assert.equal(s.started.length, 2);
});

test("pagination rejects missing or repeated cursors", async () => {
  const s = setup();
  await assert.rejects(s.api.pages(async () => ({ nodes: [], pageInfo: { hasNextPage: true, endCursor: null } })), /Invalid pagination cursor/);
  await assert.rejects(s.api.pages(async () => ({ nodes: [], pageInfo: { hasNextPage: true, endCursor: "same" } })), /Invalid pagination cursor/);
});

const properties = (...lines) => ["## Objective", "", "Preserve this text.", "", "### Backlog Properties", "", ...lines].join("\n");
test("Backlog Properties parser rejects unknown fields, duplicates and non-native references", () => {
  const s = setup();
  const parse = s.api.parseBacklogProperties;
  assert.equal(parse("No metadata"), null);
  assert.equal(parse("~~~markdown\n### Backlog Properties\n- Type: Task\n~~~"), null);
  assert.equal(parse("<!--\n### Backlog Properties\n- Type: Task\n-->"), null);
  for (const body of [
    properties("- Status: Ready"),
    "## Backlog Properties\n- Priority: P0",
    properties("### Relationships", "- Blocking: #43"),
    properties("- Priority: P0", "## Notes", "No metadata after this heading"),
    properties("- Priority: P1", "- Priority: P0"),
    properties("- Blocked by: #1, #1"),
    properties("- Parent issue: #1, #2"),
    properties("- Blocked by: other/repo#1"),
    properties("- Type: Task", "### Backlog Properties", "- Priority: P1"),
  ]) assert.throws(() => parse(body));
  const parsed = parse(properties("- Type: Task", "- Priority: P0", "- Blocked by: #43, #44"));
  assert.equal(parsed.entries.length, 3);
  assert.deepEqual(Array.from(parsed.entries[2].value), [43,44]);
});

test("sync native type, priority and dependency on Backlog even at zero capacity", async () => {
  const s = setup();
  s.setReady([42,43]);
  s.setStatus(42, "Backlog");
  s.setStatus(43, "Backlog");
  s.setBody(42, properties("- Type: Task", "- Priority: P0", "- Blocked by: #43"));
  for (let i=0;i<3;i++) s.history.push({ id:"active"+i, workflow:"work-item-agent", status:"waiting" });
  const result = await run(s.dispatcher.body({}, { id:"sync" }));
  assert.equal(result[0].synced.length, 3);
  assert.equal(s.types.get(42).id, "task");
  assert.equal(s.priorities.get(42), "p0");
  assert.equal(s.depMap.get(42)[0].id, "issue43");
  assert.equal(s.status(42), "Backlog");
  assert.match(s.body(42), /Preserve this text/);
  assert.doesNotMatch(s.body(42), /Backlog Properties/);
  assert.equal(s.started.length, 0);
  await assert.rejects(run(s.dispatcher.body({}, { id:"next" })), /No actionable/);
  assert.equal(s.depMap.get(42).length, 1);
});

test("sync Blocking and parent/sub-issue relationships before dispatch; parent never competes", async () => {
  const s = setup();
  s.setReady([42,43,44,45]);
  s.setStatus(42, "Backlog");
  s.setStatus(43, "Backlog");
  s.setStatus(45, "Backlog");
  s.setBody(42, properties("- Blocking: #43", "- Parent issue: #44", "- Sub-issues: #45"));
  await run(s.dispatcher.body({}, { id:"sync" }));
  assert.equal(s.depMap.get(43)[0].id, "issue42");
  assert.equal(s.parents.get(42), "issue44");
  assert.equal(s.parents.get(45), "issue42");
  assert.equal(s.started.length, 0);
});

test("sync dependency before dispatch so a Ready target is not launched", async () => {
  const s = setup();
  s.setReady([42,43]);
  s.setStatus(43, "Backlog");
  s.setBody(43, properties("- Blocking: #42"));
  await run(s.dispatcher.body({}, { id:"sync" }));
  assert.equal(s.depMap.get(42)[0].id, "issue43");
  assert.equal(s.started.length, 0);
});

test("partial failure preserves pending metadata and native existing relationships", async () => {
  const s = setup();
  s.setReady([42,43,44]);
  s.setBody(42, properties("- Type: Task", "- Priority: P0", "- Blocked by: #43"));
  s.setDeps(42, [open("issue44")]);
  s.failProperty("priority");
  const result = await run(s.dispatcher.body({}, { id:"partial" }));
  assert.match(result[0].error, /Priority/);
  assert.equal(s.types.get(42).id, "task");
  assert.match(s.body(42), /Priority: P0/);
  assert.doesNotMatch(s.body(42), /Type: Task|Blocked by:/);
  assert.deepEqual(s.depMap.get(42).map(d=>d.id), ["issue44","issue43"]);
  assert.equal(s.started.length,0);
  s.failProperty("");
  await run(s.dispatcher.body({}, { id:"recover" }));
  assert.equal(s.priorities.get(42), "p0");
  assert.doesNotMatch(s.body(42), /Backlog Properties/);
  assert.equal(s.depMap.get(42).length,2);
});

test("untrusted author/editor, conflicting native metadata and cyclic relationships fail closed", async () => {
  for (const mode of ["author","editor","conflict","cycle","self","missing"]) {
    const s=setup();
    s.setReady([42,43]);
    s.setBody(42, properties("- Type: Task","- Blocked by: #" + (mode==="self"?42:mode==="missing"?99:43)));
    if (mode==="author") s.setAuthor(42,"outsider");
    if (mode==="editor") s.setEditor(42,"outsider");
    if (mode==="conflict") s.types.set(42,{ id:"bug",name:"Bug" });
    if (mode==="cycle") s.setDeps(43,[open("issue42")]);
    const result=await run(s.dispatcher.body({}, { id:mode }));
    assert.ok(result[0].error,mode);
    assert.equal(s.started.length,0);
    assert.match(s.body(42),/Backlog Properties/);
    if(mode!=="conflict") assert.equal((s.depMap.get(42)??[]).length,0);
    if(mode==="conflict") assert.equal(s.types.get(42).id,"bug");
  }
});

test("a concurrent body edit is not overwritten after native sync", async () => {
  const s=setup();
  s.setReady([42,43]);
  s.setBody(42,properties("- Blocked by: #43"));
  s.editDuringSync();
  const result=await run(s.dispatcher.body({}, {id:"edited"}));
  assert.match(result[0].error,/Body changed/);
  assert.match(s.body(42),/Concurrent edit/);
  assert.match(s.body(42),/Backlog Properties/);
  assert.equal(s.started.length,0);
});

test("a queued worker rechecks pending inverse metadata before claim", async () => {
  const s=setup();
  s.setReady([42,43]);
  await run(s.api.dispatch(s.reg,42,"tick"));
  s.setBody(43,properties("- Blocking: #42"));
  const {id,payload}=s.started[0];
  await assert.rejects(run(s.worker.body(payload,{id})),/no longer eligible/);
  assert.equal(s.agentCalls.length,0);
  assert.equal(s.status(42),"Ready");
});

test("cleanup preserves non-metadata sections and whitespace", () => {
  const s = setup();
  const before = "## Objective\r\n\r\nKeep this.  \r\n\r\n";
  const body = before + "### Backlog Properties\r\n\r\n- Type: Task\r\n\r\n";
  const parsed = s.api.parseBacklogProperties(body);
  assert.equal(s.api.remainingBody(parsed,new Map([["Type",true]]),body),before.slice(0,-2));
});

test("failed body cleanup retries without repeating a verified native mutation", async () => {
  const s = setup();
  s.setReady([42,43]);
  s.setBody(42,properties("- Blocked by: #43"));
  s.failProperty("body");
  const first = await run(s.dispatcher.body({}, {id:"first"}));
  assert.match(first[0].error,/cleanup not verified/);
  assert.equal(s.depMap.get(42).length,1);
  assert.match(s.body(42),/Backlog Properties/);
  assert.equal(s.started.length,0);
  s.failProperty("");
  await run(s.dispatcher.body({}, {id:"retry"}));
  assert.equal(s.depMap.get(42).length,1);
  assert.doesNotMatch(s.body(42),/Backlog Properties/);
  assert.equal(s.commands.filter(c=>c.args.some(a=>a.includes("addBlockedBy(input:"))).length,1);
});

test("stale relationship and body reads recover and dispatch in the same tick", async () => {
  const s = setup();
  s.setReady([42,43,44]);
  s.setStatus(43, "Blocked");
  s.setStatus(44, "Blocked");
  s.setBody(42, properties("- Priority: P0", "- Blocking: #43, #44"));
  s.setLag(2, 2);
  const result = await run(s.dispatcher.body({}, { id: "same-tick" }));
  assert.deepEqual(Array.from(result[0].synced), ["Priority", "Blocking"]);
  assert.equal(result[1].issueNumber, 42);
  assert.equal(s.started.length, 1);
  assert.equal(s.depMap.get(43)[0].id, "issue42");
  assert.equal(s.depMap.get(44)[0].id, "issue42");
  assert.doesNotMatch(s.body(42), /Backlog Properties/);
  assert.equal(s.commands.filter(c => c.args.some(a => a.includes("addBlockedBy(input:"))).length, 2);
  assert.equal(s.commands.filter(c => c.args.some(a => a.includes("issue(number:"))).length, 2);
  assert.ok(s.delays.includes(500));
  assert.ok(s.delays.includes(1000));
});

test("partial relationship sync removes only verified targets and continues after a deterministic rejection", async () => {
  const s = setup();
  s.setReady([42,43,44,45]);
  s.setStatus(43, "In Progress");
  s.setStatus(44, "Blocked");
  s.setStatus(45, "Blocked");
  s.setBody(42, properties("- Priority: P0", "- Blocking: #43, #44, #45"));
  const result = await run(s.dispatcher.body({}, { id: "partial-links" }));
  assert.match(result[0].error, /Blocking #43: Relationship target is active/);
  assert.deepEqual(Array.from(result[0].syncedRelationships.Blocking), [44,45]);
  assert.match(s.body(42), /- Blocking: #43\s*$/);
  assert.doesNotMatch(s.body(42), /#44|#45|Priority:/);
  assert.equal(s.started.length, 0);
  s.setStatus(43, "Blocked");
  const next = await run(s.dispatcher.body({}, { id: "resume-links" }));
  assert.equal(next[1].issueNumber, 42);
  assert.equal(s.depMap.get(44).length, 1);
  assert.equal(s.depMap.get(45).length, 1);
});

test("unconfirmed graph write defers later graph mutations and keeps metadata pending", async () => {
  const s = setup();
  s.setReady([42,43,44]);
  s.setStatus(43, "Blocked");
  s.setStatus(44, "Blocked");
  s.setBody(42, properties("- Blocking: #43, #44"));
  s.setLag(20, 0);
  const result = await run(s.dispatcher.body({}, { id: "uncertain" }));
  assert.match(result[0].error, /Blocking #43: Dependency not verified/);
  assert.match(result[0].error, /Blocking #44: deferred/);
  assert.equal(s.depMap.get(43).length, 1);
  assert.equal(s.depMap.has(44), false);
  assert.equal(s.started.length, 0);
  assert.match(s.body(42), /#43, #44/);
});

test("legacy heading fails closed rather than silently ignoring pending metadata", async () => {
  const s = setup();
  s.setBody(42, "## Backlog Properties\n- Priority: P0");
  const result = await run(s.dispatcher.body({}, { id: "legacy" }));
  assert.match(result[0].error, /Invalid Backlog Properties/);
  assert.equal(s.started.length, 0);
});
