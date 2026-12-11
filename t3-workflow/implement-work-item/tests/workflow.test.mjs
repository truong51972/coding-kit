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
  let ready = [n], failStart = false, failAgent = false;
  let agentValue = { outcome: "review-ready", summary: "Agent report posted" }, pendingAgent;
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
      agentCalls.push({ name, opts });
      if (failAgent) return { outcome: "failed", reason: "private password=secret" };
      if (pendingAgent) {
        pendingAgent.enter();
        // Model T3 keeping a structured step open across idle turns.
        if (opts.returns && opts.quiet) agentValue = await pendingAgent.result;
      }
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
      if (query.includes("projectsV2")) value = { data: { repository: { projectsV2: { pageInfo, nodes: [{ id: "board", closed: false, field: { options: [{ name: "Ready" }] } }] } } } };
      else value = { data: { node: { closed: false, items: { pageInfo, nodes: ready.map(number => ({
        isArchived: false, fieldValueByName: { name: "Ready" }, content: { number, state: "OPEN", repository: { nameWithOwner: repo } },
      })) } } } };
    } else if (args[0] === "issue" && args[1] === "view") value = { state: "OPEN" };
    else if (args[0] === "api" && args.includes("--slurp")) value = [comments.map(body => ({ body }))];
    else if (args[0] === "issue" && args[1] === "comment") { comments.push(args.at(-1)); value = ""; }
    if (value === undefined) throw Error("Unexpected command " + args[0]);
    return { stdout: typeof value === "string" ? value : JSON.stringify(value) };
  };
  const ctx = vm.createContext({ T3, Effect, Schema, Option: { isNone: x => !!x.none },
    execFile: () => {}, promisify: () => execute, realpath: async p => p, process, console });
  vm.runInContext(source + '\nCONFIG.projects=["/mock"]; globalThis.api={dispatch,observeNonReady,claim,briefFor,fallbackReport,entry,execution,pages};', ctx);
  const api = ctx.api;
  const worker = defs.find(d => d.name === "work-item-agent");
  const dispatcher = defs.find(d => d.name === "work-item-dispatcher");
  const end = id => Object.assign(history.find(r => r.id === id), { status: "stopped", endedAt: "2026-12-11T10:00:00Z" });
  return { api, worker, dispatcher, repo, n, url, reg, data, history, started, agentCalls, comments, commands, end,
    setReady: value => { ready = value; }, loseStart: () => { failStart = true; }, failAgent: () => { failAgent = true; },
    setAgentValue: value => { agentValue = value; },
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

test("dispatch only once while Ready, including after terminal completion", async () => {
  const s = setup(), dispatch = (id, force) => run(s.api.dispatch(s.reg, s.n, id, force));
  assert.equal(await dispatch("tick1"), true);
  assert.equal(await dispatch("tick2", true), false);
  s.end(s.started[0].id);
  assert.equal(await dispatch("tick3"), false);
  assert.equal(s.started.length, 1);
  await run(s.api.observeNonReady(s.reg, []));
  assert.equal(await dispatch("tick4"), true);
  assert.equal(s.started.length, 2);
});

test("explicit requeue permits a terminal item that never left Ready", async () => {
  const s = setup();
  await run(s.api.dispatch(s.reg, s.n, "tick1"));
  s.end(s.started[0].id);
  assert.equal(await run(s.api.dispatch(s.reg, s.n, "manual2", true)), true);
  assert.equal(s.started.length, 2);
});

test("lost start response is retried using the same key, not a second agent", async () => {
  const s = setup();
  s.loseStart();
  await assert.rejects(run(s.api.dispatch(s.reg, s.n, "tick1")), /Lost start/);
  assert.equal(await run(s.api.dispatch(s.reg, s.n, "tick2")), false);
  s.end(s.started[0].id);
  await run(s.api.dispatch(s.reg, s.n, "tick3"));
  assert.equal(s.started.length, 1);
  assert.equal(await run(s.api.dispatch(s.reg, s.n, "tick4")), false);
});

test("active legacy workflow prevents a competing new agent", async () => {
  const s = setup();
  s.history.push({ id: "legacy", workflow: "implement-work-item", subject: s.url, status: "paused" });
  assert.equal(await run(s.api.dispatch(s.reg, s.n, "tick1", true)), false);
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
  assert.deepEqual(Array.from(opts.returns.outcome), ["review-ready", "blocked"]);
  assert.ok(opts.returns.summary);
  assert.match(opts.brief, /end your turn without submitting the workflow result/);
  assert.match(opts.brief, /pending CI alone is not a blocker/);
  assert.match(opts.brief, /agentic-sdlc/);
  assert.match(opts.brief, /deployment checks/);
  assert.ok(opts.brief.includes(s.url));
  await run(s.worker.opts.onEnd(payload, { id, outcome: "completed" }));
  assert.equal(s.comments.length, 0);
  assert.ok(!s.commands.some(c => c.args.includes("mutation") || c.args[0] === "push"));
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
  assert.equal(await run(s.api.dispatch(s.reg, s.n, "manual", true)), false);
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

test("worker skips an item that leaves Ready before agent starts", async () => {
  const s = setup();
  await run(s.api.dispatch(s.reg, s.n, "tick"));
  const { id, payload } = s.started[0];
  s.setReady([]);
  await assert.rejects(run(s.worker.body(payload, { id })), /no longer Ready/);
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

test("agent interruption posts one actionable fallback without secrets or board mutations", async () => {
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
  assert.ok(!s.commands.some(c => c.args.some(a => a.includes("updateProjectV2ItemFieldValue"))));
});

test("dispatcher limits launches to available capacity and hides idle ticks", async () => {
  const s = setup();
  s.setReady([42, 43, 44, 45]);
  s.history.push({ id: "active", workflow: "work-item-agent", status: "paused" });
  const result = await run(s.dispatcher.body({}, { id: "tick" }));
  assert.equal(result.length, 2);
  assert.equal(s.started.length, 2);
  await assert.rejects(run(s.dispatcher.body({}, { id: "tick2" })), /No actionable Ready/);
  assert.equal(s.started.length, 2);
});

test("pagination rejects missing or repeated cursors", async () => {
  const s = setup();
  await assert.rejects(s.api.pages(async () => ({ nodes: [], pageInfo: { hasNextPage: true, endCursor: null } })), /Invalid pagination cursor/);
  await assert.rejects(s.api.pages(async () => ({ nodes: [], pageInfo: { hasNextPage: true, endCursor: "same" } })), /Invalid pagination cursor/);
});
