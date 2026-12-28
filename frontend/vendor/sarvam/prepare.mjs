// Rebuild with node vendor/sarvam/prepare.mjs <downloaded-file> from frontend.
// Source: https://cdn.jsdelivr.net/npm/@sarvam/voice-agents-sdk@0.0.42/dist/browser.js/+esm
import { readFileSync, writeFileSync } from "node:fs";
import { createHash } from "node:crypto";
import ts from "typescript";

let code = readFileSync(process.argv[2], "utf8");
if (createHash("sha256").update(code).digest("hex") !== "68dacdc965dbe3b90da038d485626228acb27da1283b11fee8f045c785b06ddb") {
  throw Error("Review upstream SDK changes before rebuilding");
}
// Use a single session signed by PRAYOGA. Never expose provider credentials or log socket URLs.
const begin = code.indexOf("async getSignedUrl(){");
code = code.slice(0, begin) + `async getSignedUrl(){
  const { url, reference_id } = await this.config.sign();
  if(this.shouldStop) throw new Error("Cancelled");
  return {signedUrl:this.modifySignedUrlString(this.addUserIdentifierParamsToString(url)),referenceId:reference_id}
}` + code.slice(code.indexOf("addCustomHeaders(e){",begin));
// Clean up timers and delayed microphone permission results on end or navigation.
code = code.replaceAll("setInterval(()=>this.flushSendQueue(),100)", "this.shouldStop || (this.flushTimer=setInterval(()=>this.flushSendQueue(),100))")
  // PRAYOGA runs this SDK in browsers only.
  .replace('require("ws")', "globalThis.WebSocket")
  .replace("isConnected(){return!this.isWsClosed()}", "isConnected(){return this.ws?.readyState===1}")
  .replace("async stop(){this.sessionEndInitiator", "async stop(){clearInterval(this.flushTimer);this.sessionEndInitiator")
  .replace("this.runWebSocketLoop(r),","this.runWebSocketLoop(r).catch(()=>this.setState(m.ERROR)),")
  .replace("this.mediaStream=await this.getMicStreamWithFallback(),", "this.mediaStream=await this.getMicStreamWithFallback();if(!this.audioContext || this.audioContext.state==='closed'){this.mediaStream.getTracks().forEach(track=>track.stop());return;}")
  .replace("await this.onWebSocketOpen(),", "await this.onWebSocketOpen();if(this.shouldStop){await this.onStop();return;}")
  .split("//# sourceMappingURL=")[0];
const quiet = ctx => {
  function visit(node) {
    if (ts.isCallExpression(node) && node.expression.getText().startsWith("console.")) return ts.factory.createVoidZero();
    return ts.visitEachChild(node, visit, ctx);
  }
  return root => ts.visitNode(root, visit);
};
const out = ts.transpileModule(code, { compilerOptions: { target: ts.ScriptTarget.ESNext, module: ts.ModuleKind.ESNext,
  removeComments: true }, transformers: {before:[quiet]}, reportDiagnostics: true });
if (out.diagnostics.length) throw Error("Invalid SDK source");
writeFileSync(new URL("./browser.mjs",import.meta.url),"// Sarvam AI @sarvam/voice-agents-sdk 0.0.42 MIT. See LICENSE and prepare.mjs.\n"+out.outputText);
