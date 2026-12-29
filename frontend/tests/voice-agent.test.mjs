import test from "node:test";
import assert from "node:assert/strict";
import { setImmediate as tick } from "node:timers/promises";

let socket;
function capture(instance) { socket = instance; }
class Socket extends EventTarget {
  readyState = 0;
  messages = [];
  constructor(url) {
    super();
    this.url = new URL(url);
    capture(this);
  }
  send(msg) { this.messages.push(msg); }
  close() { this.readyState = 3; this.dispatchEvent(new Event("close")); }
}
globalThis.window = { WebSocket: Socket };
const { ConversationAgent } = await import("../vendor/sarvam/browser.mjs");
const session = { url: "wss://apps.sarvam.ai/socket?token=test", reference_id: "ref" };
function create(sign) {
  return new ConversationAgent({
    apiKey: "",
    config: {sign, agent_variables:{skill:"test skill"}, initial_bot_message:"teach it back", interaction_type:"call", user_identifier_type:"custom",
      user_identifier:"anonymous", input_sample_rate:16000, output_sample_rate:16000},
    audioInterface: {async start(){},async stop(){}, interrupt(){},async output(){}},
  });
}

test("signed browser call opens, mutes and stops", async () => {
  const agent = create(async () => session);
  await agent.start();
  try {
    assert.equal(agent.isConnected(),false);
    assert.equal(socket.url.searchParams.get("user_identifier"),"anonymous");
    assert.equal(socket.url.searchParams.get("token"),"test");
    socket.readyState = 1;
    socket.dispatchEvent(new Event("open"));
    await tick();
    assert.ok(socket.messages.length);
    const start = JSON.parse(socket.messages[0]);
    assert.equal(start.agent_variables.skill,"test skill");
    assert.equal(start.initial_bot_message,"teach it back");
    assert.equal(await agent.waitForConnect(1),true);
    agent.mute();
    assert.equal(agent.isMuted(),true);
    agent.unmute();
    assert.equal(agent.isMuted(),false);
  } finally { await agent.stop(); }
  assert.equal(socket.readyState,3);
});

test("end during signing prevents a late connection", async () => {
  socket = undefined;
  let resolve;
  const agent = create(() => new Promise(done => { resolve = done; }));
  const pending = agent.start();
  await tick();
  await agent.stop();
  resolve(session);
  await assert.rejects(pending);
  assert.equal(socket,undefined);
});
