// Sarvam AI @sarvam/voice-agents-sdk 0.0.42 MIT. See LICENSE and prepare.mjs.
var W;
(function (i) { i.LINEAR16 = "audio/wav"; })(W || (W = {}));
var $;
(function (i) { i.MEDIA = "media", i.ACTION = "action", i.SYSTEM = "system", i.EVENT = "event"; })($ || ($ = {}));
var U;
(function (i) { i.PENDING = "pending", i.COMPLETED = "completed", i.FAILED = "failed"; })(U || (U = {}));
var q;
(function (i) { i.MEDIA = "media", i.ACTION = "action", i.SYSTEM = "system"; })(q || (q = {}));
var v;
(function (i) { i.SERVER = "server", i.CLIENT = "client"; })(v || (v = {}));
var y;
(function (i) { i.AUDIO_CHUNK = "server.media.audio_chunk", i.AUDIO = "server.media.audio", i.TEXT = "server.media.text", i.TEXT_CHUNK = "server.media.text_chunk", i.PING = "server.system.ping", i.INTERACTION_END = "server.action.interaction_end", i.INTERACTION_CONNECTED = "server.action.interaction_connected", i.USER_SPEECH_START = "server.event.user_speech_start", i.USER_SPEECH_END = "server.event.user_speech_end", i.USER_INTERRUPT = "server.event.user_interrupt", i.VARIABLE_UPDATE = "server.event.variable_update", i.LANGUAGE_CHANGE = "server.event.language_change", i.STATE_TRANSITION = "server.event.state_transition", i.TRANSCRIPTION = "server.event.transcription", i.KB_QUERY = "server.event.kb_query", i.TOOL_CALL = "server.event.tool_call"; })(y || (y = {}));
var T;
(function (i) { i.AUDIO_CHUNK = "client.media.audio_chunk", i.TEXT = "client.media.text", i.TEXT_CHUNK = "client.media.text_chunk", i.AUDIO = "client.media.audio", i.INTERACTION_START = "client.action.interaction_start", i.INTERACTION_END = "client.action.interaction_end", i.VARIABLE_UPDATE = "client.action.variable_update", i.LANGUAGE_CHANGE = "client.action.language_change", i.STATE_TRANSITION = "client.action.state_transition", i.PONG = "client.system.pong"; })(T || (T = {}));
var _;
(function (i) { i.CHAT = "chat", i.CALL = "call"; })(_ || (_ = {}));
var z;
(function (i) { i.PHONE_NUMBER = "phone_number", i.EMAIL = "email", i.CUSTOM = "custom", i.UNKNOWN = "unknown"; })(z || (z = {}));
var J;
(function (i) { i.USER = "user", i.BOT = "bot"; })(J || (J = {}));
var m;
(function (i) { i.IDLE = "idle", i.CONNECTING = "connecting", i.CONNECTED = "connected", i.LISTENING = "listening", i.SPEAKING = "speaking", i.ERROR = "error"; })(m || (m = {}));
class A extends Error {
    code;
    statusCode;
    constructor(e, t, r) { super(e), this.name = "SDKError", this.code = t, this.statusCode = r, Error.captureStackTrace && Error.captureStackTrace(this, this.constructor); }
}
class V extends A {
    retryAfter;
    constructor(e, t = 60) { super(e, "RATE_LIMITED", 429), this.name = "RateLimitError", this.retryAfter = t; }
}
class X extends A {
    constructor(e) { super(e, "AUTHENTICATION_FAILED", 401), this.name = "AuthenticationError"; }
}
class Z extends A {
    constructor(e) { super(e, "FORBIDDEN", 403), this.name = "ForbiddenError"; }
}
class j extends A {
    constructor(e) { super(e, "NOT_FOUND", 404), this.name = "NotFoundError"; }
}
class ee extends A {
    constructor(e, t = 500) { super(e, "SERVER_ERROR", t), this.name = "ServerError"; }
}
function ke(i) { return { type: T.INTERACTION_START, origin: v.CLIENT, timestamp: Date.now() / 1e3, agent_variables: i.agent_variables, initial_language_name: i.initial_language_name, initial_bot_message: i.initial_bot_message, initial_state_name: i.initial_state_name }; }
function xe(i) { if (!i || typeof i != "object")
    throw new Error("Invalid message: must be an object"); if (!i.type)
    throw new Error("Invalid message: missing 'type' field"); switch (i.type) {
    case y.TEXT_CHUNK:
    case y.TEXT:
    case y.AUDIO_CHUNK:
    case y.USER_INTERRUPT:
    case y.INTERACTION_END:
    case y.INTERACTION_CONNECTED:
    case y.PING: return i;
    default: return void 0, void 0, i;
} }
var R = typeof global < "u" ? global : typeof self < "u" ? self : typeof window < "u" ? window : {}, N = R.performance || {};
N.now || N.mozNow || N.msNow || N.oNow || N.webkitNow;
var Se = {};
function be() { return typeof navigator < "u" && navigator.product === "ReactNative"; }
function _e() { if (be()) {
    if (typeof R < "u" && R.WebSocket)
        return R.WebSocket;
    if (typeof window < "u" && window.WebSocket)
        return window.WebSocket;
} if (typeof window < "u" && typeof window.WebSocket < "u")
    return window.WebSocket; if (typeof require < "u" && typeof Se < "u")
    try {
        return globalThis.WebSocket;
    }
    catch {
        throw new Error("WebSocket is not available. In Node.js, please install ws package: npm install ws");
    } throw new Error("WebSocket is not available. Please ensure you're in a supported environment."); }
class te {
    apiKey;
    config;
    baseUrl;
    interactionId;
    referenceId;
    customHeaders;
    eventCallback;
    textCallback;
    transcriptCallback;
    startCallback;
    endCallback;
    stateCallback;
    telemetryCallback;
    ws;
    shouldStop = !1;
    websocketSendQueue = [];
    disconnectedEvent;
    connectedEvent;
    currentState = m.IDLE;
    sessionStartTime;
    wsConnectStartTime;
    signedUrlStartTime;
    firstAudioSent = !1;
    firstAudioReceived = !1;
    sessionEndInitiator;
    offlineStartTime;
    boundOfflineHandler;
    boundOnlineHandler;
    constructor(e) { if (!e.config)
        throw new Error("config must be provided"); this.apiKey = e.apiKey, this.config = e.config, this.baseUrl = e.baseUrl || "https://apps.sarvam.ai/api/app-runtime/", this.eventCallback = e.eventCallback, this.textCallback = e.textCallback, this.transcriptCallback = e.transcriptCallback, this.startCallback = e.startCallback, this.endCallback = e.endCallback, this.stateCallback = e.stateCallback, this.telemetryCallback = e.telemetryCallback, this.customHeaders = e.customHeaders; }
    emitTelemetry(e, t) { if (!this.telemetryCallback)
        return; const r = { name: e, timestamp: Date.now(), sessionId: this.referenceId, interactionId: this.interactionId, properties: t }; try {
        this.telemetryCallback(r);
    }
    catch (n) {
        void 0;
    } }
    get reference_id() { if (!this.referenceId)
        throw new Error("Reference ID is not set"); return this.referenceId; }
    set reference_id(e) { this.referenceId = e; }
    isWsClosed() { return !this.ws || this.ws.readyState === 3; }
    async start() { this.sessionStartTime = Date.now(), this.firstAudioSent = !1, this.firstAudioReceived = !1, this.startNetworkMonitoring(), this.setState(m.CONNECTING), this.emitTelemetry("session_started", {}); const { signedUrl: e, referenceId: t } = await this.getSignedUrl(); this.reference_id = t, void 0, this.shouldStop = !1, this.disconnectedEvent = this.createEvent(), this.connectedEvent = this.createEvent(); const r = this.augmentWsUrlWithParams(e); void 0, this.emitTelemetry("ws_connecting", {}), this.wsConnectStartTime = Date.now(), this.runWebSocketLoop(r).catch(() => this.setState(m.ERROR)), this.startCallback && await this.startCallback(); }
    async stop() { clearInterval(this.flushTimer); this.sessionEndInitiator || (this.sessionEndInitiator = "user"), this.shouldStop = !0, this.stopNetworkMonitoring(), await this.onStop(), !this.isWsClosed() && this.ws && this.ws.close(), this.disconnectedEvent && !this.disconnectedEvent.promise && this.disconnectedEvent.resolve(), this.setState(m.IDLE), this.endCallback && await this.endCallback(); }
    async onStop() { }
    async waitForDisconnect() { this.disconnectedEvent && await this.disconnectedEvent.promise; }
    async waitForConnect(e) { if (this.isConnected())
        return !0; this.connectedEvent || (this.connectedEvent = this.createEvent()); try {
        e !== void 0 ? await Promise.race([this.connectedEvent.promise, new Promise((t, r) => setTimeout(() => r(new Error("Timeout")), e * 1e3))]) : await this.connectedEvent.promise;
    }
    catch {
        return this.isConnected();
    } return this.isConnected(); }
    isConnected() { return this.ws?.readyState === 1; }
    getInteractionId() { return this.interactionId; }
    getState() { return this.currentState; }
    setState(e) { if (this.currentState === e)
        return; const t = this.currentState; this.currentState = e, this.emitTelemetry("state_changed", { from: t, to: e }), this.stateCallback && this.stateCallback(e, t); }
    createEvent() { let e; const t = new Promise(r => { e = r; }); return { resolve: e, promise: t }; }
    constructUrl() { return `${this.baseUrl}orgs/${this.config.org_id}/workspaces/${this.config.workspace_id}/apps/${this.config.app_id}/url`; }
    addQueryParam(e, t, r) { const n = e.includes("?") ? "&" : "?"; return `${e}${n}${encodeURIComponent(t)}=${encodeURIComponent(r)}`; }
    addUserIdentifierParamsToString(e) { let t = this.addQueryParam(e, "user_identifier", this.config.user_identifier); return t = this.addQueryParam(t, "user_identifier_type", this.config.user_identifier_type), t; }
    augmentWsUrlWithParams(e) { return this.addQueryParam(e, "interaction_type", this.config.interaction_type); }
    async getSignedUrl() {
        const { url, reference_id } = await this.config.sign();
        if (this.shouldStop)
            throw new Error("Cancelled");
        return { signedUrl: this.modifySignedUrlString(this.addUserIdentifierParamsToString(url)), referenceId: reference_id };
    }
    addCustomHeaders(e) { this.customHeaders && Object.assign(e, this.customHeaders); }
    modifySignedUrlString(e) { return e; }
    async flushSendQueue() { if (!(this.isWsClosed() || !this.ws || this.ws.readyState !== 1))
        for (; this.websocketSendQueue.length > 0;) {
            const t = this.websocketSendQueue.shift(), r = JSON.stringify(t);
            this.ws.send(r);
        } }
    isReactNative() { return typeof navigator < "u" && navigator.product === "ReactNative"; }
    startNetworkMonitoring() { typeof window > "u" || typeof window.addEventListener != "function" || (this.boundOfflineHandler = () => { this.offlineStartTime = Date.now(), this.sessionEndInitiator = "network", this.emitTelemetry("network_offline", {}); }, this.boundOnlineHandler = () => { const e = this.offlineStartTime ? Date.now() - this.offlineStartTime : void 0; this.offlineStartTime = void 0, this.emitTelemetry("network_online", { offlineDurationMs: e }); }, window.addEventListener("offline", this.boundOfflineHandler), window.addEventListener("online", this.boundOnlineHandler)); }
    stopNetworkMonitoring() { typeof window > "u" || typeof window.removeEventListener != "function" || (this.boundOfflineHandler && (window.removeEventListener("offline", this.boundOfflineHandler), this.boundOfflineHandler = void 0), this.boundOnlineHandler && (window.removeEventListener("online", this.boundOnlineHandler), this.boundOnlineHandler = void 0), this.offlineStartTime = void 0); }
    async runWebSocketLoop(e) { return new Promise((t, r) => { const n = _e(), a = this.isReactNative(), s = !a && typeof window < "u" && typeof window.WebSocket < "u", c = {}, h = Object.keys(c).length > 0 ? new n(e, c) : new n(e); this.ws = h, s || a ? (h.addEventListener("open", async () => { try {
        const u = Date.now() - (this.wsConnectStartTime || Date.now());
        this.emitTelemetry("ws_connected", { durationMs: u }), await this.sendInteractionStart(), await this.onWebSocketOpen();
        if (this.shouldStop) {
            await this.onStop();
            return;
        }
        this.flushSendQueue(), this.shouldStop || (this.flushTimer = setInterval(() => this.flushSendQueue(), 100));
    }
    catch (u) {
        r(u);
    } }), h.addEventListener("message", async (u) => { try {
        const l = typeof u.data == "string" ? u.data : u.data.toString(), f = JSON.parse(l);
        await this.routeMessage(f);
    }
    catch (l) {
        void 0, this.emitTelemetry("error", { type: "message_processing", message: l instanceof Error ? l.message : String(l) });
    } }), h.addEventListener("error", u => { void 0; const l = a && u.message ? u.message : "WebSocket connection error"; a && u.message && void 0, this.sessionEndInitiator = "error", this.emitTelemetry("ws_error", { error: l }), this.setState(m.ERROR), r(new Error("WebSocket connection error")); }), h.addEventListener("close", u => { const l = this.sessionStartTime ? Date.now() - this.sessionStartTime : 0, f = this.sessionEndInitiator || "network"; this.emitTelemetry("ws_disconnected", { code: u.code, reason: u.reason || void 0, wasClean: u.wasClean }), this.emitTelemetry("session_ended", { durationMs: l, initiatedBy: f, reason: u.reason || (u.wasClean ? "clean_close" : "connection_lost") }), this.stopNetworkMonitoring(), this.sessionEndInitiator = void 0, this.ws = void 0, this.shouldStop = !0, this.disconnectedEvent && this.disconnectedEvent.resolve(), t(); })) : (h.on("open", async () => { try {
        const u = Date.now() - (this.wsConnectStartTime || Date.now());
        this.emitTelemetry("ws_connected", { durationMs: u }), await this.sendInteractionStart(), await this.onWebSocketOpen(), this.flushSendQueue(), this.shouldStop || (this.flushTimer = setInterval(() => this.flushSendQueue(), 100));
    }
    catch (u) {
        r(u);
    } }), h.on("message", async (u) => { try {
        const l = u.toString(), f = JSON.parse(l);
        await this.routeMessage(f);
    }
    catch (l) {
        void 0, this.emitTelemetry("error", { type: "message_processing", message: l instanceof Error ? l.message : String(l) });
    } }), h.on("error", u => { void 0, this.sessionEndInitiator = "error", this.emitTelemetry("ws_error", { error: u.message }), this.setState(m.ERROR), r(u); }), h.on("close", (u, l) => { const f = this.sessionStartTime ? Date.now() - this.sessionStartTime : 0, p = this.sessionEndInitiator || "network", d = l?.toString() || void 0; this.emitTelemetry("ws_disconnected", { code: u, reason: d }), this.emitTelemetry("session_ended", { durationMs: f, initiatedBy: p, reason: d || "connection_closed" }), this.stopNetworkMonitoring(), this.sessionEndInitiator = void 0, this.ws = void 0, this.shouldStop = !0, this.disconnectedEvent && this.disconnectedEvent.resolve(), t(); })); }); }
    async onWebSocketOpen() { }
    async sendInteractionStart() { if (!this.ws)
        throw new Error("WebSocket not connected"); const e = ke(this.config); if (!this.isWsClosed()) {
        const t = JSON.stringify(e);
        this.ws.send(t);
    } }
    async routeMessage(e) { try {
        const t = xe(e);
        t.type === y.TEXT ? await this.handleText(t) : t.type === y.TRANSCRIPTION ? await this.handleTranscript(t) : t.type === y.INTERACTION_END ? await this.handleInteractionEnd(t) : t.type === y.PING ? await this.handlePing(t) : t.type === y.INTERACTION_CONNECTED ? await this.handleInteractionStartAcknowledgement(t) : await this.handleCustomMessage(t);
    }
    catch (t) {
        void 0, void 0, this.emitTelemetry("error", { type: "message_parse", message: t instanceof Error ? t.message : String(t) });
    } }
    async handleCustomMessage(e) { await this.handleEvent(e); }
    async handleText(e) { try {
        this.textCallback && await this.textCallback(e);
    }
    catch (t) {
        void 0;
    } }
    async handleTranscript(e) { try {
        this.transcriptCallback && await this.transcriptCallback(e);
    }
    catch (t) {
        void 0;
    } }
    async handleEvent(e) { this.eventCallback && await this.eventCallback(e); }
    async handleInteractionStartAcknowledgement(e) { this.interactionId = e.interaction_id, this.emitTelemetry("interaction_connected", { interactionId: e.interaction_id }), this.setState(m.CONNECTED), this.setState(m.LISTENING), this.connectedEvent ? this.connectedEvent.resolve() : void 0; }
    async handleInteractionEnd(e) { this.sessionEndInitiator = "agent", this.setState(m.IDLE), this.endCallback && await this.endCallback(); }
    async handlePing(e) { try {
        if (!this.isWsClosed() && this.ws) {
            const t = { type: T.PONG, origin: v.CLIENT, timestamp: Date.now() / 1e3, event_id: e.event_id }, r = JSON.stringify(t);
            this.ws.send(r);
        }
    }
    catch (t) {
        void 0;
    } }
}
var k = [], E = [], Ie = typeof Uint8Array < "u" ? Uint8Array : Array, G = !1;
function ie() { G = !0; for (var i = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/", e = 0, t = i.length; e < t; ++e)
    k[e] = i[e], E[i.charCodeAt(e)] = e; E[45] = 62, E[95] = 63; }
function ve(i) { G || ie(); var e, t, r, n, a, s, c = i.length; if (c % 4 > 0)
    throw new Error("Invalid string. Length must be a multiple of 4"); a = i[c - 2] === "=" ? 2 : i[c - 1] === "=" ? 1 : 0, s = new Ie(c * 3 / 4 - a), r = a > 0 ? c - 4 : c; var h = 0; for (e = 0, t = 0; e < r; e += 4, t += 3)
    n = E[i.charCodeAt(e)] << 18 | E[i.charCodeAt(e + 1)] << 12 | E[i.charCodeAt(e + 2)] << 6 | E[i.charCodeAt(e + 3)], s[h++] = n >> 16 & 255, s[h++] = n >> 8 & 255, s[h++] = n & 255; return a === 2 ? (n = E[i.charCodeAt(e)] << 2 | E[i.charCodeAt(e + 1)] >> 4, s[h++] = n & 255) : a === 1 && (n = E[i.charCodeAt(e)] << 10 | E[i.charCodeAt(e + 1)] << 4 | E[i.charCodeAt(e + 2)] >> 2, s[h++] = n >> 8 & 255, s[h++] = n & 255), s; }
function Te(i) { return k[i >> 18 & 63] + k[i >> 12 & 63] + k[i >> 6 & 63] + k[i & 63]; }
function Ae(i, e, t) { for (var r, n = [], a = e; a < t; a += 3)
    r = (i[a] << 16) + (i[a + 1] << 8) + i[a + 2], n.push(Te(r)); return n.join(""); }
function re(i) { G || ie(); for (var e, t = i.length, r = t % 3, n = "", a = [], s = 16383, c = 0, h = t - r; c < h; c += s)
    a.push(Ae(i, c, c + s > h ? h : c + s)); return r === 1 ? (e = i[t - 1], n += k[e >> 2], n += k[e << 4 & 63], n += "==") : r === 2 && (e = (i[t - 2] << 8) + i[t - 1], n += k[e >> 10], n += k[e >> 4 & 63], n += k[e << 2 & 63], n += "="), a.push(n), a.join(""); }
function D(i, e, t, r, n) { var a, s, c = n * 8 - r - 1, h = (1 << c) - 1, u = h >> 1, l = -7, f = t ? n - 1 : 0, p = t ? -1 : 1, d = i[e + f]; for (f += p, a = d & (1 << -l) - 1, d >>= -l, l += c; l > 0; a = a * 256 + i[e + f], f += p, l -= 8)
    ; for (s = a & (1 << -l) - 1, a >>= -l, l += r; l > 0; s = s * 256 + i[e + f], f += p, l -= 8)
    ; if (a === 0)
    a = 1 - u;
else {
    if (a === h)
        return s ? NaN : (d ? -1 : 1) * (1 / 0);
    s = s + Math.pow(2, r), a = a - u;
} return (d ? -1 : 1) * s * Math.pow(2, a - r); }
function ne(i, e, t, r, n, a) { var s, c, h, u = a * 8 - n - 1, l = (1 << u) - 1, f = l >> 1, p = n === 23 ? Math.pow(2, -24) - Math.pow(2, -77) : 0, d = r ? 0 : a - 1, S = r ? 1 : -1, Ce = e < 0 || e === 0 && 1 / e < 0 ? 1 : 0; for (e = Math.abs(e), isNaN(e) || e === 1 / 0 ? (c = isNaN(e) ? 1 : 0, s = l) : (s = Math.floor(Math.log(e) / Math.LN2), e * (h = Math.pow(2, -s)) < 1 && (s--, h *= 2), s + f >= 1 ? e += p / h : e += p * Math.pow(2, 1 - f), e * h >= 2 && (s++, h /= 2), s + f >= l ? (c = 0, s = l) : s + f >= 1 ? (c = (e * h - 1) * Math.pow(2, n), s = s + f) : (c = e * Math.pow(2, f - 1) * Math.pow(2, n), s = 0)); n >= 8; i[t + d] = c & 255, d += S, c /= 256, n -= 8)
    ; for (s = s << n | c, u += n; u > 0; i[t + d] = s & 255, d += S, s /= 256, u -= 8)
    ; i[t + d - S] |= Ce * 128; }
var Re = {}.toString, ae = Array.isArray || function (i) { return Re.call(i) == "[object Array]"; };
var Ne = 50;
o.TYPED_ARRAY_SUPPORT = R.TYPED_ARRAY_SUPPORT !== void 0 ? R.TYPED_ARRAY_SUPPORT : !0, F();
function F() { return o.TYPED_ARRAY_SUPPORT ? 2147483647 : 1073741823; }
function b(i, e) { if (F() < e)
    throw new RangeError("Invalid typed array length"); return o.TYPED_ARRAY_SUPPORT ? (i = new Uint8Array(e), i.__proto__ = o.prototype) : (i === null && (i = new o(e)), i.length = e), i; }
function o(i, e, t) { if (!o.TYPED_ARRAY_SUPPORT && !(this instanceof o))
    return new o(i, e, t); if (typeof i == "number") {
    if (typeof e == "string")
        throw new Error("If encoding is specified then the first argument must be a string");
    return H(this, i);
} return se(this, i, e, t); }
o.poolSize = 8192, o._augment = function (i) { return i.__proto__ = o.prototype, i; };
function se(i, e, t, r) { if (typeof e == "number")
    throw new TypeError('"value" argument must not be a number'); return typeof ArrayBuffer < "u" && e instanceof ArrayBuffer ? Fe(i, e, t, r) : typeof e == "string" ? De(i, e, t) : Be(i, e); }
o.from = function (i, e, t) { return se(null, i, e, t); }, o.TYPED_ARRAY_SUPPORT && (o.prototype.__proto__ = Uint8Array.prototype, o.__proto__ = Uint8Array, typeof Symbol < "u" && Symbol.species && o[Symbol.species]);
function oe(i) { if (typeof i != "number")
    throw new TypeError('"size" argument must be a number'); if (i < 0)
    throw new RangeError('"size" argument must not be negative'); }
function Ue(i, e, t, r) { return oe(e), e <= 0 ? b(i, e) : t !== void 0 ? typeof r == "string" ? b(i, e).fill(t, r) : b(i, e).fill(t) : b(i, e); }
o.alloc = function (i, e, t) { return Ue(null, i, e, t); };
function H(i, e) { if (oe(e), i = b(i, e < 0 ? 0 : K(e) | 0), !o.TYPED_ARRAY_SUPPORT)
    for (var t = 0; t < e; ++t)
        i[t] = 0; return i; }
o.allocUnsafe = function (i) { return H(null, i); }, o.allocUnsafeSlow = function (i) { return H(null, i); };
function De(i, e, t) { if ((typeof t != "string" || t === "") && (t = "utf8"), !o.isEncoding(t))
    throw new TypeError('"encoding" must be a valid string encoding'); var r = ce(e, t) | 0; i = b(i, r); var n = i.write(e, t); return n !== r && (i = i.slice(0, n)), i; }
function Y(i, e) { var t = e.length < 0 ? 0 : K(e.length) | 0; i = b(i, t); for (var r = 0; r < t; r += 1)
    i[r] = e[r] & 255; return i; }
function Fe(i, e, t, r) { if (e.byteLength, t < 0 || e.byteLength < t)
    throw new RangeError("'offset' is out of bounds"); if (e.byteLength < t + (r || 0))
    throw new RangeError("'length' is out of bounds"); return t === void 0 && r === void 0 ? e = new Uint8Array(e) : r === void 0 ? e = new Uint8Array(e, t) : e = new Uint8Array(e, t, r), o.TYPED_ARRAY_SUPPORT ? (i = e, i.__proto__ = o.prototype) : i = Y(i, e), i; }
function Be(i, e) { if (x(e)) {
    var t = K(e.length) | 0;
    return i = b(i, t), i.length === 0 || e.copy(i, 0, 0, t), i;
} if (e) {
    if (typeof ArrayBuffer < "u" && e.buffer instanceof ArrayBuffer || "length" in e)
        return typeof e.length != "number" || et(e.length) ? b(i, 0) : Y(i, e);
    if (e.type === "Buffer" && ae(e.data))
        return Y(i, e.data);
} throw new TypeError("First argument must be a string, Buffer, ArrayBuffer, Array, or array-like object."); }
function K(i) { if (i >= F())
    throw new RangeError("Attempt to allocate Buffer larger than maximum size: 0x" + F().toString(16) + " bytes"); return i | 0; }
o.isBuffer = tt;
function x(i) { return !!(i != null && i._isBuffer); }
o.compare = function (e, t) { if (!x(e) || !x(t))
    throw new TypeError("Arguments must be Buffers"); if (e === t)
    return 0; for (var r = e.length, n = t.length, a = 0, s = Math.min(r, n); a < s; ++a)
    if (e[a] !== t[a]) {
        r = e[a], n = t[a];
        break;
    } return r < n ? -1 : n < r ? 1 : 0; }, o.isEncoding = function (e) { switch (String(e).toLowerCase()) {
    case "hex":
    case "utf8":
    case "utf-8":
    case "ascii":
    case "latin1":
    case "binary":
    case "base64":
    case "ucs2":
    case "ucs-2":
    case "utf16le":
    case "utf-16le": return !0;
    default: return !1;
} }, o.concat = function (e, t) { if (!ae(e))
    throw new TypeError('"list" argument must be an Array of Buffers'); if (e.length === 0)
    return o.alloc(0); var r; if (t === void 0)
    for (t = 0, r = 0; r < e.length; ++r)
        t += e[r].length; var n = o.allocUnsafe(t), a = 0; for (r = 0; r < e.length; ++r) {
    var s = e[r];
    if (!x(s))
        throw new TypeError('"list" argument must be an Array of Buffers');
    s.copy(n, a), a += s.length;
} return n; };
function ce(i, e) { if (x(i))
    return i.length; if (typeof ArrayBuffer < "u" && typeof ArrayBuffer.isView == "function" && (ArrayBuffer.isView(i) || i instanceof ArrayBuffer))
    return i.byteLength; typeof i != "string" && (i = "" + i); var t = i.length; if (t === 0)
    return 0; for (var r = !1;;)
    switch (e) {
        case "ascii":
        case "latin1":
        case "binary": return t;
        case "utf8":
        case "utf-8":
        case void 0: return P(i).length;
        case "ucs2":
        case "ucs-2":
        case "utf16le":
        case "utf-16le": return t * 2;
        case "hex": return t >>> 1;
        case "base64": return ye(i).length;
        default:
            if (r)
                return P(i).length;
            e = ("" + e).toLowerCase(), r = !0;
    } }
o.byteLength = ce;
function Le(i, e, t) { var r = !1; if ((e === void 0 || e < 0) && (e = 0), e > this.length || ((t === void 0 || t > this.length) && (t = this.length), t <= 0) || (t >>>= 0, e >>>= 0, t <= e))
    return ""; for (i || (i = "utf8");;)
    switch (i) {
        case "hex": return $e(this, e, t);
        case "utf8":
        case "utf-8": return fe(this, e, t);
        case "ascii": return Ke(this, e, t);
        case "latin1":
        case "binary": return Qe(this, e, t);
        case "base64": return He(this, e, t);
        case "ucs2":
        case "ucs-2":
        case "utf16le":
        case "utf-16le": return qe(this, e, t);
        default:
            if (r)
                throw new TypeError("Unknown encoding: " + i);
            i = (i + "").toLowerCase(), r = !0;
    } }
o.prototype._isBuffer = !0;
function I(i, e, t) { var r = i[e]; i[e] = i[t], i[t] = r; }
o.prototype.swap16 = function () { var e = this.length; if (e % 2 !== 0)
    throw new RangeError("Buffer size must be a multiple of 16-bits"); for (var t = 0; t < e; t += 2)
    I(this, t, t + 1); return this; }, o.prototype.swap32 = function () { var e = this.length; if (e % 4 !== 0)
    throw new RangeError("Buffer size must be a multiple of 32-bits"); for (var t = 0; t < e; t += 4)
    I(this, t, t + 3), I(this, t + 1, t + 2); return this; }, o.prototype.swap64 = function () { var e = this.length; if (e % 8 !== 0)
    throw new RangeError("Buffer size must be a multiple of 64-bits"); for (var t = 0; t < e; t += 8)
    I(this, t, t + 7), I(this, t + 1, t + 6), I(this, t + 2, t + 5), I(this, t + 3, t + 4); return this; }, o.prototype.toString = function () { var e = this.length | 0; return e === 0 ? "" : arguments.length === 0 ? fe(this, 0, e) : Le.apply(this, arguments); }, o.prototype.equals = function (e) { if (!x(e))
    throw new TypeError("Argument must be a Buffer"); return this === e ? !0 : o.compare(this, e) === 0; }, o.prototype.inspect = function () { var e = "", t = Ne; return this.length > 0 && (e = this.toString("hex", 0, t).match(/.{2}/g).join(" "), this.length > t && (e += " ... ")), "<Buffer " + e + ">"; }, o.prototype.compare = function (e, t, r, n, a) { if (!x(e))
    throw new TypeError("Argument must be a Buffer"); if (t === void 0 && (t = 0), r === void 0 && (r = e ? e.length : 0), n === void 0 && (n = 0), a === void 0 && (a = this.length), t < 0 || r > e.length || n < 0 || a > this.length)
    throw new RangeError("out of range index"); if (n >= a && t >= r)
    return 0; if (n >= a)
    return -1; if (t >= r)
    return 1; if (t >>>= 0, r >>>= 0, n >>>= 0, a >>>= 0, this === e)
    return 0; for (var s = a - n, c = r - t, h = Math.min(s, c), u = this.slice(n, a), l = e.slice(t, r), f = 0; f < h; ++f)
    if (u[f] !== l[f]) {
        s = u[f], c = l[f];
        break;
    } return s < c ? -1 : c < s ? 1 : 0; };
function ue(i, e, t, r, n) { if (i.length === 0)
    return -1; if (typeof t == "string" ? (r = t, t = 0) : t > 2147483647 ? t = 2147483647 : t < -2147483648 && (t = -2147483648), t = +t, isNaN(t) && (t = n ? 0 : i.length - 1), t < 0 && (t = i.length + t), t >= i.length) {
    if (n)
        return -1;
    t = i.length - 1;
}
else if (t < 0)
    if (n)
        t = 0;
    else
        return -1; if (typeof e == "string" && (e = o.from(e, r)), x(e))
    return e.length === 0 ? -1 : le(i, e, t, r, n); if (typeof e == "number")
    return e = e & 255, o.TYPED_ARRAY_SUPPORT && typeof Uint8Array.prototype.indexOf == "function" ? n ? Uint8Array.prototype.indexOf.call(i, e, t) : Uint8Array.prototype.lastIndexOf.call(i, e, t) : le(i, [e], t, r, n); throw new TypeError("val must be string, number or Buffer"); }
function le(i, e, t, r, n) { var a = 1, s = i.length, c = e.length; if (r !== void 0 && (r = String(r).toLowerCase(), r === "ucs2" || r === "ucs-2" || r === "utf16le" || r === "utf-16le")) {
    if (i.length < 2 || e.length < 2)
        return -1;
    a = 2, s /= 2, c /= 2, t /= 2;
} function h(d, S) { return a === 1 ? d[S] : d.readUInt16BE(S * a); } var u; if (n) {
    var l = -1;
    for (u = t; u < s; u++)
        if (h(i, u) === h(e, l === -1 ? 0 : u - l)) {
            if (l === -1 && (l = u), u - l + 1 === c)
                return l * a;
        }
        else
            l !== -1 && (u -= u - l), l = -1;
}
else
    for (t + c > s && (t = s - c), u = t; u >= 0; u--) {
        for (var f = !0, p = 0; p < c; p++)
            if (h(i, u + p) !== h(e, p)) {
                f = !1;
                break;
            }
        if (f)
            return u;
    } return -1; }
o.prototype.includes = function (e, t, r) { return this.indexOf(e, t, r) !== -1; }, o.prototype.indexOf = function (e, t, r) { return ue(this, e, t, r, !0); }, o.prototype.lastIndexOf = function (e, t, r) { return ue(this, e, t, r, !1); };
function Pe(i, e, t, r) { t = Number(t) || 0; var n = i.length - t; r ? (r = Number(r), r > n && (r = n)) : r = n; var a = e.length; if (a % 2 !== 0)
    throw new TypeError("Invalid hex string"); r > a / 2 && (r = a / 2); for (var s = 0; s < r; ++s) {
    var c = parseInt(e.substr(s * 2, 2), 16);
    if (isNaN(c))
        return s;
    i[t + s] = c;
} return s; }
function Me(i, e, t, r) { return M(P(e, i.length - t), i, t, r); }
function he(i, e, t, r) { return M(Ze(e), i, t, r); }
function Oe(i, e, t, r) { return he(i, e, t, r); }
function We(i, e, t, r) { return M(ye(e), i, t, r); }
function Ge(i, e, t, r) { return M(je(e, i.length - t), i, t, r); }
o.prototype.write = function (e, t, r, n) { if (t === void 0)
    n = "utf8", r = this.length, t = 0;
else if (r === void 0 && typeof t == "string")
    n = t, r = this.length, t = 0;
else if (isFinite(t))
    t = t | 0, isFinite(r) ? (r = r | 0, n === void 0 && (n = "utf8")) : (n = r, r = void 0);
else
    throw new Error("Buffer.write(string, encoding, offset[, length]) is no longer supported"); var a = this.length - t; if ((r === void 0 || r > a) && (r = a), e.length > 0 && (r < 0 || t < 0) || t > this.length)
    throw new RangeError("Attempt to write outside buffer bounds"); n || (n = "utf8"); for (var s = !1;;)
    switch (n) {
        case "hex": return Pe(this, e, t, r);
        case "utf8":
        case "utf-8": return Me(this, e, t, r);
        case "ascii": return he(this, e, t, r);
        case "latin1":
        case "binary": return Oe(this, e, t, r);
        case "base64": return We(this, e, t, r);
        case "ucs2":
        case "ucs-2":
        case "utf16le":
        case "utf-16le": return Ge(this, e, t, r);
        default:
            if (s)
                throw new TypeError("Unknown encoding: " + n);
            n = ("" + n).toLowerCase(), s = !0;
    } }, o.prototype.toJSON = function () { return { type: "Buffer", data: Array.prototype.slice.call(this._arr || this, 0) }; };
function He(i, e, t) { return e === 0 && t === i.length ? re(i) : re(i.slice(e, t)); }
function fe(i, e, t) { t = Math.min(i.length, t); for (var r = [], n = e; n < t;) {
    var a = i[n], s = null, c = a > 239 ? 4 : a > 223 ? 3 : a > 191 ? 2 : 1;
    if (n + c <= t) {
        var h, u, l, f;
        switch (c) {
            case 1:
                a < 128 && (s = a);
                break;
            case 2:
                h = i[n + 1], (h & 192) === 128 && (f = (a & 31) << 6 | h & 63, f > 127 && (s = f));
                break;
            case 3:
                h = i[n + 1], u = i[n + 2], (h & 192) === 128 && (u & 192) === 128 && (f = (a & 15) << 12 | (h & 63) << 6 | u & 63, f > 2047 && (f < 55296 || f > 57343) && (s = f));
                break;
            case 4: h = i[n + 1], u = i[n + 2], l = i[n + 3], (h & 192) === 128 && (u & 192) === 128 && (l & 192) === 128 && (f = (a & 15) << 18 | (h & 63) << 12 | (u & 63) << 6 | l & 63, f > 65535 && f < 1114112 && (s = f));
        }
    }
    s === null ? (s = 65533, c = 1) : s > 65535 && (s -= 65536, r.push(s >>> 10 & 1023 | 55296), s = 56320 | s & 1023), r.push(s), n += c;
} return Ye(r); }
var de = 4096;
function Ye(i) { var e = i.length; if (e <= de)
    return String.fromCharCode.apply(String, i); for (var t = "", r = 0; r < e;)
    t += String.fromCharCode.apply(String, i.slice(r, r += de)); return t; }
function Ke(i, e, t) { var r = ""; t = Math.min(i.length, t); for (var n = e; n < t; ++n)
    r += String.fromCharCode(i[n] & 127); return r; }
function Qe(i, e, t) { var r = ""; t = Math.min(i.length, t); for (var n = e; n < t; ++n)
    r += String.fromCharCode(i[n]); return r; }
function $e(i, e, t) { var r = i.length; (!e || e < 0) && (e = 0), (!t || t < 0 || t > r) && (t = r); for (var n = "", a = e; a < t; ++a)
    n += Xe(i[a]); return n; }
function qe(i, e, t) { for (var r = i.slice(e, t), n = "", a = 0; a < r.length; a += 2)
    n += String.fromCharCode(r[a] + r[a + 1] * 256); return n; }
o.prototype.slice = function (e, t) { var r = this.length; e = ~~e, t = t === void 0 ? r : ~~t, e < 0 ? (e += r, e < 0 && (e = 0)) : e > r && (e = r), t < 0 ? (t += r, t < 0 && (t = 0)) : t > r && (t = r), t < e && (t = e); var n; if (o.TYPED_ARRAY_SUPPORT)
    n = this.subarray(e, t), n.__proto__ = o.prototype;
else {
    var a = t - e;
    n = new o(a, void 0);
    for (var s = 0; s < a; ++s)
        n[s] = this[s + e];
} return n; };
function w(i, e, t) { if (i % 1 !== 0 || i < 0)
    throw new RangeError("offset is not uint"); if (i + e > t)
    throw new RangeError("Trying to access beyond buffer length"); }
o.prototype.readUIntLE = function (e, t, r) { e = e | 0, t = t | 0, r || w(e, t, this.length); for (var n = this[e], a = 1, s = 0; ++s < t && (a *= 256);)
    n += this[e + s] * a; return n; }, o.prototype.readUIntBE = function (e, t, r) { e = e | 0, t = t | 0, r || w(e, t, this.length); for (var n = this[e + --t], a = 1; t > 0 && (a *= 256);)
    n += this[e + --t] * a; return n; }, o.prototype.readUInt8 = function (e, t) { return t || w(e, 1, this.length), this[e]; }, o.prototype.readUInt16LE = function (e, t) { return t || w(e, 2, this.length), this[e] | this[e + 1] << 8; }, o.prototype.readUInt16BE = function (e, t) { return t || w(e, 2, this.length), this[e] << 8 | this[e + 1]; }, o.prototype.readUInt32LE = function (e, t) { return t || w(e, 4, this.length), (this[e] | this[e + 1] << 8 | this[e + 2] << 16) + this[e + 3] * 16777216; }, o.prototype.readUInt32BE = function (e, t) { return t || w(e, 4, this.length), this[e] * 16777216 + (this[e + 1] << 16 | this[e + 2] << 8 | this[e + 3]); }, o.prototype.readIntLE = function (e, t, r) { e = e | 0, t = t | 0, r || w(e, t, this.length); for (var n = this[e], a = 1, s = 0; ++s < t && (a *= 256);)
    n += this[e + s] * a; return a *= 128, n >= a && (n -= Math.pow(2, 8 * t)), n; }, o.prototype.readIntBE = function (e, t, r) { e = e | 0, t = t | 0, r || w(e, t, this.length); for (var n = t, a = 1, s = this[e + --n]; n > 0 && (a *= 256);)
    s += this[e + --n] * a; return a *= 128, s >= a && (s -= Math.pow(2, 8 * t)), s; }, o.prototype.readInt8 = function (e, t) { return t || w(e, 1, this.length), this[e] & 128 ? (255 - this[e] + 1) * -1 : this[e]; }, o.prototype.readInt16LE = function (e, t) { t || w(e, 2, this.length); var r = this[e] | this[e + 1] << 8; return r & 32768 ? r | 4294901760 : r; }, o.prototype.readInt16BE = function (e, t) { t || w(e, 2, this.length); var r = this[e + 1] | this[e] << 8; return r & 32768 ? r | 4294901760 : r; }, o.prototype.readInt32LE = function (e, t) { return t || w(e, 4, this.length), this[e] | this[e + 1] << 8 | this[e + 2] << 16 | this[e + 3] << 24; }, o.prototype.readInt32BE = function (e, t) { return t || w(e, 4, this.length), this[e] << 24 | this[e + 1] << 16 | this[e + 2] << 8 | this[e + 3]; }, o.prototype.readFloatLE = function (e, t) { return t || w(e, 4, this.length), D(this, e, !0, 23, 4); }, o.prototype.readFloatBE = function (e, t) { return t || w(e, 4, this.length), D(this, e, !1, 23, 4); }, o.prototype.readDoubleLE = function (e, t) { return t || w(e, 8, this.length), D(this, e, !0, 52, 8); }, o.prototype.readDoubleBE = function (e, t) { return t || w(e, 8, this.length), D(this, e, !1, 52, 8); };
function g(i, e, t, r, n, a) { if (!x(i))
    throw new TypeError('"buffer" argument must be a Buffer instance'); if (e > n || e < a)
    throw new RangeError('"value" argument is out of bounds'); if (t + r > i.length)
    throw new RangeError("Index out of range"); }
o.prototype.writeUIntLE = function (e, t, r, n) { if (e = +e, t = t | 0, r = r | 0, !n) {
    var a = Math.pow(2, 8 * r) - 1;
    g(this, e, t, r, a, 0);
} var s = 1, c = 0; for (this[t] = e & 255; ++c < r && (s *= 256);)
    this[t + c] = e / s & 255; return t + r; }, o.prototype.writeUIntBE = function (e, t, r, n) { if (e = +e, t = t | 0, r = r | 0, !n) {
    var a = Math.pow(2, 8 * r) - 1;
    g(this, e, t, r, a, 0);
} var s = r - 1, c = 1; for (this[t + s] = e & 255; --s >= 0 && (c *= 256);)
    this[t + s] = e / c & 255; return t + r; }, o.prototype.writeUInt8 = function (e, t, r) { return e = +e, t = t | 0, r || g(this, e, t, 1, 255, 0), o.TYPED_ARRAY_SUPPORT || (e = Math.floor(e)), this[t] = e & 255, t + 1; };
function B(i, e, t, r) { e < 0 && (e = 65535 + e + 1); for (var n = 0, a = Math.min(i.length - t, 2); n < a; ++n)
    i[t + n] = (e & 255 << 8 * (r ? n : 1 - n)) >>> (r ? n : 1 - n) * 8; }
o.prototype.writeUInt16LE = function (e, t, r) { return e = +e, t = t | 0, r || g(this, e, t, 2, 65535, 0), o.TYPED_ARRAY_SUPPORT ? (this[t] = e & 255, this[t + 1] = e >>> 8) : B(this, e, t, !0), t + 2; }, o.prototype.writeUInt16BE = function (e, t, r) { return e = +e, t = t | 0, r || g(this, e, t, 2, 65535, 0), o.TYPED_ARRAY_SUPPORT ? (this[t] = e >>> 8, this[t + 1] = e & 255) : B(this, e, t, !1), t + 2; };
function L(i, e, t, r) { e < 0 && (e = 4294967295 + e + 1); for (var n = 0, a = Math.min(i.length - t, 4); n < a; ++n)
    i[t + n] = e >>> (r ? n : 3 - n) * 8 & 255; }
o.prototype.writeUInt32LE = function (e, t, r) { return e = +e, t = t | 0, r || g(this, e, t, 4, 4294967295, 0), o.TYPED_ARRAY_SUPPORT ? (this[t + 3] = e >>> 24, this[t + 2] = e >>> 16, this[t + 1] = e >>> 8, this[t] = e & 255) : L(this, e, t, !0), t + 4; }, o.prototype.writeUInt32BE = function (e, t, r) { return e = +e, t = t | 0, r || g(this, e, t, 4, 4294967295, 0), o.TYPED_ARRAY_SUPPORT ? (this[t] = e >>> 24, this[t + 1] = e >>> 16, this[t + 2] = e >>> 8, this[t + 3] = e & 255) : L(this, e, t, !1), t + 4; }, o.prototype.writeIntLE = function (e, t, r, n) { if (e = +e, t = t | 0, !n) {
    var a = Math.pow(2, 8 * r - 1);
    g(this, e, t, r, a - 1, -a);
} var s = 0, c = 1, h = 0; for (this[t] = e & 255; ++s < r && (c *= 256);)
    e < 0 && h === 0 && this[t + s - 1] !== 0 && (h = 1), this[t + s] = (e / c >> 0) - h & 255; return t + r; }, o.prototype.writeIntBE = function (e, t, r, n) { if (e = +e, t = t | 0, !n) {
    var a = Math.pow(2, 8 * r - 1);
    g(this, e, t, r, a - 1, -a);
} var s = r - 1, c = 1, h = 0; for (this[t + s] = e & 255; --s >= 0 && (c *= 256);)
    e < 0 && h === 0 && this[t + s + 1] !== 0 && (h = 1), this[t + s] = (e / c >> 0) - h & 255; return t + r; }, o.prototype.writeInt8 = function (e, t, r) { return e = +e, t = t | 0, r || g(this, e, t, 1, 127, -128), o.TYPED_ARRAY_SUPPORT || (e = Math.floor(e)), e < 0 && (e = 255 + e + 1), this[t] = e & 255, t + 1; }, o.prototype.writeInt16LE = function (e, t, r) { return e = +e, t = t | 0, r || g(this, e, t, 2, 32767, -32768), o.TYPED_ARRAY_SUPPORT ? (this[t] = e & 255, this[t + 1] = e >>> 8) : B(this, e, t, !0), t + 2; }, o.prototype.writeInt16BE = function (e, t, r) { return e = +e, t = t | 0, r || g(this, e, t, 2, 32767, -32768), o.TYPED_ARRAY_SUPPORT ? (this[t] = e >>> 8, this[t + 1] = e & 255) : B(this, e, t, !1), t + 2; }, o.prototype.writeInt32LE = function (e, t, r) { return e = +e, t = t | 0, r || g(this, e, t, 4, 2147483647, -2147483648), o.TYPED_ARRAY_SUPPORT ? (this[t] = e & 255, this[t + 1] = e >>> 8, this[t + 2] = e >>> 16, this[t + 3] = e >>> 24) : L(this, e, t, !0), t + 4; }, o.prototype.writeInt32BE = function (e, t, r) { return e = +e, t = t | 0, r || g(this, e, t, 4, 2147483647, -2147483648), e < 0 && (e = 4294967295 + e + 1), o.TYPED_ARRAY_SUPPORT ? (this[t] = e >>> 24, this[t + 1] = e >>> 16, this[t + 2] = e >>> 8, this[t + 3] = e & 255) : L(this, e, t, !1), t + 4; };
function pe(i, e, t, r, n, a) { if (t + r > i.length)
    throw new RangeError("Index out of range"); if (t < 0)
    throw new RangeError("Index out of range"); }
function me(i, e, t, r, n) { return n || pe(i, e, t, 4), ne(i, e, t, r, 23, 4), t + 4; }
o.prototype.writeFloatLE = function (e, t, r) { return me(this, e, t, !0, r); }, o.prototype.writeFloatBE = function (e, t, r) { return me(this, e, t, !1, r); };
function we(i, e, t, r, n) { return n || pe(i, e, t, 8), ne(i, e, t, r, 52, 8), t + 8; }
o.prototype.writeDoubleLE = function (e, t, r) { return we(this, e, t, !0, r); }, o.prototype.writeDoubleBE = function (e, t, r) { return we(this, e, t, !1, r); }, o.prototype.copy = function (e, t, r, n) { if (r || (r = 0), !n && n !== 0 && (n = this.length), t >= e.length && (t = e.length), t || (t = 0), n > 0 && n < r && (n = r), n === r || e.length === 0 || this.length === 0)
    return 0; if (t < 0)
    throw new RangeError("targetStart out of bounds"); if (r < 0 || r >= this.length)
    throw new RangeError("sourceStart out of bounds"); if (n < 0)
    throw new RangeError("sourceEnd out of bounds"); n > this.length && (n = this.length), e.length - t < n - r && (n = e.length - t + r); var a = n - r, s; if (this === e && r < t && t < n)
    for (s = a - 1; s >= 0; --s)
        e[s + t] = this[s + r];
else if (a < 1e3 || !o.TYPED_ARRAY_SUPPORT)
    for (s = 0; s < a; ++s)
        e[s + t] = this[s + r];
else
    Uint8Array.prototype.set.call(e, this.subarray(r, r + a), t); return a; }, o.prototype.fill = function (e, t, r, n) { if (typeof e == "string") {
    if (typeof t == "string" ? (n = t, t = 0, r = this.length) : typeof r == "string" && (n = r, r = this.length), e.length === 1) {
        var a = e.charCodeAt(0);
        a < 256 && (e = a);
    }
    if (n !== void 0 && typeof n != "string")
        throw new TypeError("encoding must be a string");
    if (typeof n == "string" && !o.isEncoding(n))
        throw new TypeError("Unknown encoding: " + n);
}
else
    typeof e == "number" && (e = e & 255); if (t < 0 || this.length < t || this.length < r)
    throw new RangeError("Out of range index"); if (r <= t)
    return this; t = t >>> 0, r = r === void 0 ? this.length : r >>> 0, e || (e = 0); var s; if (typeof e == "number")
    for (s = t; s < r; ++s)
        this[s] = e;
else {
    var c = x(e) ? e : P(new o(e, n).toString()), h = c.length;
    for (s = 0; s < r - t; ++s)
        this[s + t] = c[s % h];
} return this; };
var ze = /[^+\/0-9A-Za-z-_]/g;
function Je(i) { if (i = Ve(i).replace(ze, ""), i.length < 2)
    return ""; for (; i.length % 4 !== 0;)
    i = i + "="; return i; }
function Ve(i) { return i.trim ? i.trim() : i.replace(/^\s+|\s+$/g, ""); }
function Xe(i) { return i < 16 ? "0" + i.toString(16) : i.toString(16); }
function P(i, e) { e = e || 1 / 0; for (var t, r = i.length, n = null, a = [], s = 0; s < r; ++s) {
    if (t = i.charCodeAt(s), t > 55295 && t < 57344) {
        if (!n) {
            if (t > 56319) {
                (e -= 3) > -1 && a.push(239, 191, 189);
                continue;
            }
            else if (s + 1 === r) {
                (e -= 3) > -1 && a.push(239, 191, 189);
                continue;
            }
            n = t;
            continue;
        }
        if (t < 56320) {
            (e -= 3) > -1 && a.push(239, 191, 189), n = t;
            continue;
        }
        t = (n - 55296 << 10 | t - 56320) + 65536;
    }
    else
        n && (e -= 3) > -1 && a.push(239, 191, 189);
    if (n = null, t < 128) {
        if ((e -= 1) < 0)
            break;
        a.push(t);
    }
    else if (t < 2048) {
        if ((e -= 2) < 0)
            break;
        a.push(t >> 6 | 192, t & 63 | 128);
    }
    else if (t < 65536) {
        if ((e -= 3) < 0)
            break;
        a.push(t >> 12 | 224, t >> 6 & 63 | 128, t & 63 | 128);
    }
    else if (t < 1114112) {
        if ((e -= 4) < 0)
            break;
        a.push(t >> 18 | 240, t >> 12 & 63 | 128, t >> 6 & 63 | 128, t & 63 | 128);
    }
    else
        throw new Error("Invalid code point");
} return a; }
function Ze(i) { for (var e = [], t = 0; t < i.length; ++t)
    e.push(i.charCodeAt(t) & 255); return e; }
function je(i, e) { for (var t, r, n, a = [], s = 0; s < i.length && !((e -= 2) < 0); ++s)
    t = i.charCodeAt(s), r = t >> 8, n = t % 256, a.push(n), a.push(r); return a; }
function ye(i) { return ve(Je(i)); }
function M(i, e, t, r) { for (var n = 0; n < r && !(n + t >= e.length || n >= i.length); ++n)
    e[n + t] = i[n]; return n; }
function et(i) { return i !== i; }
function tt(i) { return i != null && (!!i._isBuffer || ge(i) || it(i)); }
function ge(i) { return !!i.constructor && typeof i.constructor.isBuffer == "function" && i.constructor.isBuffer(i); }
function it(i) { return typeof i.readFloatLE == "function" && typeof i.slice == "function" && ge(i.slice(0, 0)); }
function O(i) { if (typeof o < "u" && o.from) {
    const e = o.from(i, "base64"), t = new Uint8Array(e.length);
    for (let r = 0; r < e.length; r++)
        t[r] = e[r];
    return t;
}
else {
    const e = atob(i), t = new Uint8Array(e.length);
    for (let r = 0; r < e.length; r++)
        t[r] = e.charCodeAt(r);
    return t;
} }
function rt(i) { if (typeof o < "u" && o.isBuffer && o.isBuffer(i))
    return i.toString("base64"); let e; if (i instanceof ArrayBuffer ? e = new Uint8Array(i) : i instanceof Uint8Array ? e = i : e = new Uint8Array(i), typeof o < "u" && o.from)
    return o.from(e).toString("base64"); {
    let t = "";
    for (let r = 0; r < e.length; r++)
        t += String.fromCharCode(e[r]);
    return btoa(t);
} }
class nt {
    queue = [];
    shouldStop = !1;
    processing = !1;
    handler;
    resolveWaiting;
    sampleRate;
    headroomMs;
    sleepTimer;
    resolveSleep;
    constructor(e, t) { this.handler = e, this.sampleRate = t?.sampleRate ?? 16e3, this.headroomMs = t?.headroomMs ?? 30; }
    enqueue(e) { this.queue.push(e), this.resolveWaiting && (this.resolveWaiting(), this.resolveWaiting = void 0); }
    start() { this.processing || (this.shouldStop = !1, this.processing = !0, this.processQueue()); }
    stop() { this.shouldStop = !0, this.processing = !1, this.cancelSleep(), this.resolveWaiting && (this.resolveWaiting(), this.resolveWaiting = void 0); }
    clear() { this.queue = [], this.cancelSleep(); }
    get length() { return this.queue.length; }
    chunkDurationMs(e) { if (!e.audio_base64)
        return 0; try {
        const r = O(e.audio_base64).length / 2, n = e.sample_rate ?? this.sampleRate;
        return r / n * 1e3;
    }
    catch {
        return 0;
    } }
    cancelSleep() { this.sleepTimer != null && (clearTimeout(this.sleepTimer), this.sleepTimer = void 0), this.resolveSleep && (this.resolveSleep(), this.resolveSleep = void 0); }
    sleep(e) { return e <= 0 ? Promise.resolve() : new Promise(t => { this.resolveSleep = t, this.sleepTimer = setTimeout(() => { this.sleepTimer = void 0, this.resolveSleep = void 0, t(); }, e); }); }
    async processQueue() { for (; !this.shouldStop;) {
        for (; this.queue.length > 0 && !this.shouldStop;) {
            const e = this.queue.shift(), t = this.chunkDurationMs(e);
            try {
                await this.handler(e);
            }
            catch (n) {
                void 0;
            }
            if (this.shouldStop)
                break;
            const r = t - this.headroomMs;
            r > 0 && await this.sleep(r);
        }
        if (this.shouldStop)
            break;
        await new Promise(e => { this.resolveWaiting = e; });
    } this.processing = !1; }
}
class C extends te {
    audioInterface;
    audioCallback;
    audioLevelCallback;
    audioQueue;
    audioWarningLogged = !1;
    _isMuted = !1;
    silenceInterval = null;
    silenceChunk = null;
    static SILENCE_RMS_THRESHOLD = .01;
    utteranceCompleted = !1;
    playbackAudioMs = 0;
    playbackStartedAt = 0;
    playbackDrainTimer = null;
    constructor(e) { super({ apiKey: e.apiKey, config: e.config, eventCallback: e.eventCallback, startCallback: e.startCallback, endCallback: e.endCallback, textCallback: e.textCallback, transcriptCallback: e.transcriptCallback, stateCallback: e.stateCallback, telemetryCallback: e.telemetryCallback, baseUrl: e.baseUrl, platform: e.platform, customHeaders: e.customHeaders }), this.audioCallback = e.audioCallback, this.audioInterface = e.audioInterface, this.audioLevelCallback = e.audioLevelCallback, this.audioQueue = new nt(async (t) => { await this.handleAudio(t); }, { sampleRate: e.config.output_sample_rate }); }
    static SILENCE_CHUNK_MS = 30;
    static SILENCE_INTERVAL_MS = 25;
    getSilenceChunk() { if (!this.silenceChunk) {
        const t = Math.floor(this.config.input_sample_rate * (C.SILENCE_CHUNK_MS / 1e3)) * 2;
        this.silenceChunk = new Uint8Array(t);
    } return this.silenceChunk; }
    startSilenceLoop() { this.silenceInterval === null && (this.silenceInterval = setInterval(async () => { if (this._isMuted && !this.isWsClosed())
        try {
            await this.sendAudio(this.getSilenceChunk());
        }
        catch { } }, C.SILENCE_INTERVAL_MS)); }
    stopSilenceLoop() { this.silenceInterval !== null && (clearInterval(this.silenceInterval), this.silenceInterval = null); }
    mute() { this._isMuted = !0, this.startSilenceLoop(), this.emitTelemetry("user_muted", {}); }
    unmute() { this._isMuted = !1, this.stopSilenceLoop(), this.emitTelemetry("user_unmuted", {}); }
    get isMuted() { return this._isMuted; }
    calculateRMS(e) { try {
        const t = O(e), r = new Int16Array(t.buffer, t.byteOffset, t.length / 2);
        if (r.length === 0)
            return 0;
        let n = 0;
        for (let a = 0; a < r.length; a++) {
            const s = r[a] / 32768;
            n += s * s;
        }
        return Math.sqrt(n / r.length);
    }
    catch (t) {
        return void 0, 0;
    } }
    hasActualSpeech(e) { return this.calculateRMS(e) > C.SILENCE_RMS_THRESHOLD; }
    calculateAudioLevel(e) { const t = Math.floor(e.length / 2); if (t <= 0)
        return { rms: 0, peak: 0, db: -120 }; const r = new Int16Array(e.buffer, e.byteOffset, t); let n = 0, a = 0; for (let h = 0; h < r.length; h++) {
        const u = r[h] / 32768, l = Math.abs(u);
        l > a && (a = l), n += u * u;
    } const s = Math.sqrt(n / r.length), c = 20 * Math.log10(Math.max(s, 1e-8)); return { rms: s, peak: a, db: c }; }
    async sendAudio(e) { if (this.isWsClosed())
        throw new Error("WebSocket is not connected"); const t = rt(e), r = { type: T.AUDIO_CHUNK, origin: v.CLIENT, timestamp: Date.now() / 1e3, audio_base64: t, format: W.LINEAR16, sample_rate: this.config.input_sample_rate }; if (this.websocketSendQueue.push(r), await this.flushSendQueue(), !this.firstAudioSent && this.sessionStartTime) {
        this.firstAudioSent = !0;
        const n = Date.now() - this.sessionStartTime;
        this.emitTelemetry("first_audio_packet_sent", { latencyMs: n });
    } }
    modifySignedUrlString(e) { let t = this.addQueryParam(e, "input_sample_rate", String(this.config.input_sample_rate)); return t = this.addQueryParam(t, "output_sample_rate", String(this.config.output_sample_rate)), t; }
    augmentWsUrlWithParams(e) { return this.addQueryParam(e, "interaction_type", "call"); }
    async onStop() { this.stopSilenceLoop(), this._isMuted = !1, this.clearPlaybackDrainTimer(), this.resetPlaybackTracking(), this.utteranceCompleted = !1, this.audioQueue.stop(), this.audioInterface && (await this.audioInterface.stop(), this.emitTelemetry("audio_interface_stopped", {})); }
    async onWebSocketOpen() { this.audioInterface && (this.emitTelemetry("audio_interface_started", {}), "setOutputLevelCallback" in this.audioInterface && this.audioLevelCallback && this.audioInterface.setOutputLevelCallback(t => { this.getState() === m.SPEAKING && this.audioLevelCallback({ direction: "output", rms: t.rms, peak: t.peak, db: t.db, sampleRate: this.config.output_sample_rate }); }), await this.audioInterface.start(async (t, r) => { try {
        if (this.audioLevelCallback && this.getState() !== m.SPEAKING) {
            const { rms: n, peak: a, db: s } = this.calculateAudioLevel(t);
            this.audioLevelCallback({ direction: "input", rms: n, peak: a, db: s, sampleRate: this.config.input_sample_rate });
        }
        this.ws && this.ws.readyState === 1 && !this._isMuted && await this.sendAudio(t);
    }
    catch (n) {
        void 0, this.emitTelemetry("error", { type: "audio_capture", message: n instanceof Error ? n.message : String(n) });
    } })), this.audioQueue.start(); }
    async handleCustomMessage(e) { if (e.type === y.AUDIO_CHUNK) {
        const t = e;
        if (!this.firstAudioReceived && t.audio_base64 && this.sessionStartTime) {
            this.firstAudioReceived = !0;
            const r = Date.now() - this.sessionStartTime;
            this.emitTelemetry("first_audio_packet_received", { latencyMs: r });
        }
        if (t.status === U.COMPLETED)
            this.utteranceCompleted = !0, this.scheduleListeningTransition();
        else if (t.status === U.PENDING && t.audio_base64) {
            this.utteranceCompleted = !1, this.clearPlaybackDrainTimer();
            const n = O(t.audio_base64).length / 2 / this.config.output_sample_rate * 1e3;
            this.playbackStartedAt === 0 && (this.playbackStartedAt = Date.now()), this.playbackAudioMs += n, this.hasActualSpeech(t.audio_base64) && this.getState() !== m.SPEAKING && this.setState(m.SPEAKING);
        }
        this.audioQueue.enqueue(t);
    }
    else
        e.type === y.USER_INTERRUPT ? (this.utteranceCompleted = !1, this.clearPlaybackDrainTimer(), this.playbackAudioMs = 0, this.playbackStartedAt = 0, this.setState(m.LISTENING), this.emitTelemetry("user_interrupted", {}), this.audioQueue.clear(), this.audioInterface && this.audioInterface.interrupt(), await this.handleEvent(e)) : await this.handleEvent(e); }
    async handleAudio(e) { try {
        if (!this.audioInterface && !this.audioCallback) {
            this.audioWarningLogged || (void 0, this.audioWarningLogged = !0);
            return;
        }
        if (e.audio_base64) {
            const t = O(e.audio_base64);
            if (this.audioLevelCallback && this.audioInterface && !("setOutputLevelCallback" in this.audioInterface) && this.getState() === m.SPEAKING) {
                const { rms: r, peak: n, db: a } = this.calculateAudioLevel(t);
                this.audioLevelCallback({ direction: "output", rms: r, peak: n, db: a, sampleRate: this.config.output_sample_rate });
            }
            this.audioInterface && await this.audioInterface.output(t, this.config.output_sample_rate);
        }
        this.audioCallback && await this.audioCallback(e);
    }
    catch (t) {
        void 0, this.emitTelemetry("error", { type: "audio_playback", message: t instanceof Error ? t.message : String(t) });
    } }
    clearPlaybackDrainTimer() { this.playbackDrainTimer && (clearTimeout(this.playbackDrainTimer), this.playbackDrainTimer = null); }
    scheduleListeningTransition() { if (this.clearPlaybackDrainTimer(), this.getState() !== m.SPEAKING) {
        this.resetPlaybackTracking();
        return;
    } const e = this.playbackStartedAt > 0 ? Date.now() - this.playbackStartedAt : 0, t = Math.max(0, this.playbackAudioMs - e) + 200; this.playbackDrainTimer = setTimeout(() => { this.playbackDrainTimer = null, this.getState() === m.SPEAKING && this.utteranceCompleted && (this.utteranceCompleted = !1, this.resetPlaybackTracking(), this.setState(m.LISTENING)); }, t); }
    resetPlaybackTracking() { this.playbackAudioMs = 0, this.playbackStartedAt = 0; }
    async start() { this.audioWarningLogged = !1, await super.start(); }
}
class Q extends te {
    constructor(e) { super({ apiKey: e.apiKey, config: e.config, eventCallback: e.eventCallback, startCallback: e.startCallback, endCallback: e.endCallback, textCallback: e.textCallback, transcriptCallback: e.transcriptCallback, stateCallback: e.stateCallback, telemetryCallback: e.telemetryCallback, baseUrl: e.baseUrl, platform: e.platform, customHeaders: e.customHeaders }); }
    async sendText(e) { if (this.isWsClosed())
        throw new Error("WebSocket is not connected"); const t = { type: T.TEXT, origin: v.CLIENT, timestamp: Date.now() / 1e3, text: e }; this.websocketSendQueue.push(t), await this.flushSendQueue(); }
}
class Ee {
    agent;
    constructor(e) {
        const t = e.config.interaction_type, r = e.baseUrl || "https://apps.sarvam.ai/api/app-runtime/";
        if (t === _.CALL) {
            if (!e.audioInterface)
                throw new Error(`audioInterface is required for CALL interactions. Please provide an audioInterface instance:
  - For web/browser: new BrowserAudioInterface()
  - For React Native: new RNAudioInterface()
Example: new ConversationAgent({ audioInterface: new BrowserAudioInterface(), ... })`);
            this.agent = new C({ apiKey: e.apiKey, config: e.config, audioInterface: e.audioInterface, audioCallback: e.audioCallback, audioLevelCallback: e.audioLevelCallback, eventCallback: e.eventCallback, startCallback: e.startCallback, endCallback: e.endCallback, textCallback: e.textCallback, transcriptCallback: e.transcriptCallback, stateCallback: e.stateCallback, telemetryCallback: e.telemetryCallback, platform: e.platform, baseUrl: r, customHeaders: e.customHeaders });
        }
        else if (t === _.CHAT)
            this.agent = new Q({ apiKey: e.apiKey, config: e.config, eventCallback: e.eventCallback, startCallback: e.startCallback, endCallback: e.endCallback, textCallback: e.textCallback, transcriptCallback: e.transcriptCallback, stateCallback: e.stateCallback, telemetryCallback: e.telemetryCallback, platform: e.platform, baseUrl: r, customHeaders: e.customHeaders });
        else
            throw new Error(`Unsupported interaction_type: ${t}. Supported types are: ${_.CALL}, ${_.CHAT}`);
    }
    get reference_id() { return this.agent.reference_id; }
    set reference_id(e) { this.agent.reference_id = e; }
    async start() { await this.agent.start(); }
    async stop() { await this.agent.stop(); }
    async waitForDisconnect() { await this.agent.waitForDisconnect(); }
    async waitForConnect(e) { return await this.agent.waitForConnect(e); }
    isConnected() { return this.agent.isConnected(); }
    getInteractionId() { return this.agent.getInteractionId(); }
    getState() { return this.agent.getState(); }
    async sendAudio(e) { if (this.agent instanceof C)
        await this.agent.sendAudio(e);
    else
        throw new Error("sendAudio() is only available for voice/call interactions"); }
    async sendText(e) { if (this.agent instanceof Q)
        await this.agent.sendText(e);
    else
        throw new Error("sendText() is only available for text/chat interactions"); }
    mute() { if (this.agent instanceof C)
        this.agent.mute();
    else
        throw new Error("mute() is only available for voice/call interactions"); }
    unmute() { if (this.agent instanceof C)
        this.agent.unmute();
    else
        throw new Error("unmute() is only available for voice/call interactions"); }
    isMuted() { return this.agent instanceof C ? this.agent.isMuted : !1; }
    getAgentType() { return this.agent instanceof C ? "voice" : "text"; }
    isVoiceAgent() { return this.agent instanceof C; }
    isTextAgent() { return this.agent instanceof Q; }
}
async function at(i, e, t) { const r = new Ee({ apiKey: e, config: i, audioInterface: t?.audioInterface, audioCallback: t?.audioCallback, eventCallback: t?.eventCallback, textCallback: t?.textCallback, transcriptCallback: t?.transcriptCallback, stateCallback: t?.stateCallback, telemetryCallback: t?.telemetryCallback, startCallback: t?.startCallback, endCallback: t?.endCallback, baseUrl: t?.baseUrl, platform: t?.platform, customHeaders: t?.customHeaders }); return await r.start(), r; }
class st {
    audioContext;
    mediaStream;
    inputWorklet;
    sourceNode;
    inputCallback;
    sampleRate;
    isRecording = !1;
    inputGainNode;
    inputResampleIdx = 0;
    inputResamplePrev = 0;
    inputChunkMs = 30;
    inputChunkBytes = 0;
    inputByteRing;
    inputByteRingSize = 0;
    inputByteWrite = 0;
    inputByteRead = 0;
    inputByteCount = 0;
    playbackContext;
    nextPlayTime = 0;
    activeSources = new Set;
    outputLevelCallback;
    outputGainNode;
    outputGain;
    removeUnlockListeners;
    constructor(e = 16e3, t = {}) { this.sampleRate = e, this.outputLevelCallback = t.outputLevelCallback, this.outputGain = t.outputGain ?? 1; }
    setOutputLevelCallback(e) { this.outputLevelCallback = e; }
    setOutputGain(e) { this.outputGain = e, this.outputGainNode && (this.outputGainNode.gain.value = e); }
    getOutputGain() { return this.outputGain; }
    async start(e) { this.inputCallback = e, this.audioContext = new AudioContext, this.playbackContext = new AudioContext, this.outputGainNode = this.playbackContext.createGain(), this.outputGainNode.gain.value = this.outputGain, this.outputGainNode.connect(this.playbackContext.destination), this.armUnlockListeners(), await this.tryResumeContext(this.audioContext), await this.tryResumeContext(this.playbackContext), this.inputChunkBytes = Math.floor(this.sampleRate * this.inputChunkMs / 1e3) * 2, this.inputByteRingSize = Math.max(this.inputChunkBytes * 50, this.inputChunkBytes * 2), this.inputByteRing = new Uint8Array(this.inputByteRingSize), this.inputByteWrite = 0, this.inputByteRead = 0, this.inputByteCount = 0, this.inputResampleIdx = 0, this.inputResamplePrev = 0, this.nextPlayTime = 0, this.mediaStream = await this.getMicStreamWithFallback(); if (!this.audioContext || this.audioContext.state === 'closed') {
        this.mediaStream.getTracks().forEach(track => track.stop());
        return;
    } this.sourceNode = this.audioContext.createMediaStreamSource(this.mediaStream), await this.setupInputWorklet(), this.isRecording = !0; }
    async stop() { this.isRecording = !1, this.removeUnlockListeners?.(), this.removeUnlockListeners = void 0, this.mediaStream?.getTracks().forEach(e => e.stop()), this.mediaStream = void 0, this.inputWorklet?.disconnect(), this.inputWorklet = void 0, this.inputGainNode?.disconnect(), this.inputGainNode = void 0, this.sourceNode?.disconnect(), this.sourceNode = void 0, this.interrupt(), this.outputGainNode?.disconnect(), this.outputGainNode = void 0, this.audioContext && (await this.audioContext.close(), this.audioContext = void 0), this.playbackContext && (await this.playbackContext.close(), this.playbackContext = void 0), this.inputByteRing = void 0, this.inputByteRingSize = 0, this.inputByteWrite = 0, this.inputByteRead = 0, this.inputByteCount = 0; }
    async output(e, t = 16e3) { if (!this.playbackContext)
        return; this.playbackContext.state === "suspended" && await this.playbackContext.resume(); const r = this.decodeInt16PCM(e); if (r.length === 0)
        return; const n = this.playbackContext.sampleRate, a = t === n ? r : this.resampleForOutput(r, t, n), s = this.playbackContext.createBuffer(1, a.length, n); s.getChannelData(0).set(a); const c = this.playbackContext.createBufferSource(); c.buffer = s, this.outputGainNode ? c.connect(this.outputGainNode) : c.connect(this.playbackContext.destination), this.activeSources.add(c), c.onended = () => this.activeSources.delete(c); const h = this.playbackContext.currentTime; if (this.nextPlayTime <= h && (this.nextPlayTime = h), c.start(this.nextPlayTime), this.nextPlayTime += s.duration, this.outputLevelCallback) {
        let u = 0, l = 0;
        for (let d = 0; d < a.length; d++) {
            const S = Math.abs(a[d]);
            S > l && (l = S), u += a[d] * a[d];
        }
        const f = Math.sqrt(u / a.length), p = 20 * Math.log10(Math.max(f, 1e-8));
        this.outputLevelCallback({ rms: f, peak: l, db: p });
    } }
    interrupt() { for (const e of this.activeSources)
        try {
            e.stop();
        }
        catch { } this.activeSources.clear(), this.nextPlayTime = 0; }
    async setupInputWorklet() {
        if (!this.audioContext || !this.sourceNode)
            return;
        await this.loadWorklet(this.audioContext, `
      class Capture extends AudioWorkletProcessor {
        process(inputs) {
          const ch = inputs[0]?.[0];
          if (ch) this.port.postMessage(ch.slice(0));
          return true;
        }
      }
      registerProcessor('capture', Capture);
    `), this.inputWorklet = new AudioWorkletNode(this.audioContext, "capture"), this.inputWorklet.port.onmessage = t => { if (!this.isRecording || !this.inputCallback)
            return; const r = t.data; this.handleCapturedSamples(r).catch(() => { }); }, this.sourceNode.connect(this.inputWorklet), this.inputGainNode = this.audioContext.createGain(), this.inputGainNode.gain.value = 0, this.inputWorklet.connect(this.inputGainNode), this.inputGainNode.connect(this.audioContext.destination);
    }
    resampleForOutput(e, t, r) { if (e.length === 0 || t === r)
        return e; const n = t / r, a = Math.ceil(e.length / n), s = new Float32Array(a); for (let c = 0; c < a; c++) {
        const h = c * n, u = Math.floor(h), l = h - u, f = e[Math.min(u, e.length - 1)], p = e[Math.min(u + 1, e.length - 1)];
        s[c] = f + (p - f) * l;
    } return s; }
    async loadWorklet(e, t) { const r = new Blob([t], { type: "application/javascript" }), n = URL.createObjectURL(r); try {
        await e.audioWorklet.addModule(n);
        return;
    }
    catch { }
    finally {
        URL.revokeObjectURL(n);
    } const a = this.toDataUrl(t); await e.audioWorklet.addModule(a); }
    async getMicStreamWithFallback() { const e = { channelCount: 1, echoCancellation: !0, noiseSuppression: !0, autoGainControl: !0 }; try {
        return await navigator.mediaDevices.getUserMedia({ audio: { ...e, sampleRate: this.sampleRate } });
    }
    catch {
        try {
            return await navigator.mediaDevices.getUserMedia({ audio: { ...e } });
        }
        catch {
            return await navigator.mediaDevices.getUserMedia({ audio: !0 });
        }
    } }
    async handleCapturedSamples(e) { this.audioContext && this.audioContext.state === "suspended" && await this.tryResumeContext(this.audioContext); const t = this.audioContext?.sampleRate || this.sampleRate, r = t === this.sampleRate ? e : this.resampleFloat32(e, t, this.sampleRate); this.enqueuePcmBytes(r), await this.flushInputChunks(); }
    enqueuePcmBytes(e) { if (!(!this.inputByteRing || this.inputByteRingSize <= 0))
        for (let t = 0; t < e.length; t++) {
            const r = Math.max(-1, Math.min(1, e[t])), n = Math.round(r < 0 ? r * 32768 : r * 32767);
            this.writeInputByte(n & 255), this.writeInputByte(n >> 8 & 255);
        } }
    writeInputByte(e) { this.inputByteRing && (this.inputByteRing[this.inputByteWrite] = e, this.inputByteWrite = (this.inputByteWrite + 1) % this.inputByteRingSize, this.inputByteCount < this.inputByteRingSize ? this.inputByteCount++ : this.inputByteRead = (this.inputByteRead + 1) % this.inputByteRingSize); }
    async flushInputChunks() { if (!(!this.inputCallback || !this.inputByteRing || this.inputChunkBytes <= 0))
        for (; this.inputByteCount >= this.inputChunkBytes;) {
            const e = new Uint8Array(this.inputChunkBytes);
            for (let t = 0; t < e.length; t++)
                e[t] = this.inputByteRing[this.inputByteRead], this.inputByteRead = (this.inputByteRead + 1) % this.inputByteRingSize;
            this.inputByteCount -= this.inputChunkBytes, await this.inputCallback(e, e.length / 2);
        } }
    resampleFloat32(e, t, r) { if (e.length === 0 || t === r)
        return e; const n = t / r, a = Math.max(0, Math.floor((e.length - this.inputResampleIdx) / n) + 2), s = new Float32Array(a); let c = 0, h = this.inputResampleIdx; for (; h < e.length;) {
        const u = Math.floor(h), l = h - u, f = u === 0 ? this.inputResamplePrev : e[u - 1], p = e[u];
        s[c++] = f + (p - f) * l, h += n;
    } return this.inputResampleIdx = h - e.length, this.inputResamplePrev = e[e.length - 1], s.subarray(0, c); }
    armUnlockListeners() { if (typeof document > "u" || this.removeUnlockListeners)
        return; const e = () => { this.tryResumeContext(this.audioContext), this.tryResumeContext(this.playbackContext); const r = !this.audioContext || this.audioContext.state === "running", n = !this.playbackContext || this.playbackContext.state === "running"; r && n && (this.removeUnlockListeners?.(), this.removeUnlockListeners = void 0); }, t = { capture: !0, passive: !0 }; document.addEventListener("pointerdown", e, t), document.addEventListener("keydown", e, t), document.addEventListener("touchstart", e, t), this.removeUnlockListeners = () => { document.removeEventListener("pointerdown", e, t), document.removeEventListener("keydown", e, t), document.removeEventListener("touchstart", e, t); }; }
    async tryResumeContext(e) { if (!(!e || e.state === "running"))
        try {
            await e.resume();
        }
        catch { } }
    toDataUrl(e) { const t = new TextEncoder().encode(e); let r = ""; const n = 32768; for (let a = 0; a < t.length; a += n)
        r += String.fromCharCode(...t.subarray(a, a + n)); return `data:application/javascript;base64,${btoa(r)}`; }
    decodeInt16PCM(e) { let t = e; if (e.length >= 44 && e[0] === 82 && e[1] === 73 && e[2] === 70 && e[3] === 70) {
        let a = 12;
        for (; a + 8 <= e.length;) {
            const s = String.fromCharCode(e[a], e[a + 1], e[a + 2], e[a + 3]), c = e[a + 4] | e[a + 5] << 8 | e[a + 6] << 16 | e[a + 7] << 24;
            if (s === "data") {
                t = e.slice(a + 8, Math.min(a + 8 + c, e.length));
                break;
            }
            a += 8 + c + c % 2;
        }
    } t.length % 2 !== 0 && (t = t.slice(0, -1)); const r = t.length / 2, n = new Float32Array(r); for (let a = 0; a < r; a++) {
        const s = t[a * 2], c = t[a * 2 + 1];
        let h = s | c << 8;
        h >= 32768 && (h -= 65536), n[a] = h / 32768;
    } return n; }
}
export { m as AgentState, X as AuthenticationError, st as BrowserAudioInterface, Ee as ConversationAgent, Z as ForbiddenError, _ as InteractionType, j as NotFoundError, V as RateLimitError, A as SDKError, ee as ServerError, at as createConversation };
