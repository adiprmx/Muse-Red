---
name: protocol-reverse
description: Reverse engineer unknown and custom binary protocols from captures and binaries: infer framing, fields, checksums, state machines, recover Protobuf and gRPC schemas, and build repeatable dissectors and decoders.
---

# Protocol Reverse Engineering
Recover an evidence-backed specification for an unknown or undocumented protocol from wire bytes, endpoint behaviour, and client code, then prove it with a repeatable decoder.

## Overview
**Level:** <kbd>Advanced</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

Protocol reverse engineering is the disciplined reconstruction of three things
that together define a protocol, following the vocabulary used by Netzob and
the protocol-inference literature:

| Layer of the specification | Question it answers | Primary evidence |
|---|---|---|
| Vocabulary | What message types exist? | Clustered captures, opcode/type field distribution |
| Encoding / format | How is each message laid out in bytes? | Aligned messages, length/checksum relations, dissector trials |
| Grammar / procedure rules | In what order may messages be exchanged? | Session traces, request/response pairing, state inference |

A fourth and fifth element complete a usable specification in practice:

| Element | Question | Evidence |
|---|---|---|
| Semantics | What does each field mean? | Controlled variation, client code, error behaviour |
| Transport binding | How are messages carried and framed on the wire? | Lower-layer headers, stream reassembly, port and negotiation data |

### What counts as a protocol here

| Form | Examples anchored to public specifications | Typical carrier |
|---|---|---|
| Fixed-header binary | Modbus TCP MBAP header (7 bytes), DNS header (12 bytes, RFC 1035) | TCP, UDP |
| Framed binary stream | HTTP/2 frames (9-byte header, RFC 9113), WebSocket frames (RFC 6455) | TCP, TLS over TCP |
| Self-describing TLV | Protocol Buffers (tag = field number + wire type), MQTT variable header | Any byte stream or datagram |
| Text-delimited | HTTP/1.1, SMTP, Redis inline commands | TCP |
| RPC envelope | gRPC over HTTP/2 (5-byte message prefix), JSON-RPC, XML-RPC | HTTP/2, HTTP/1.1, raw TCP |
| Serial / fieldbus framing | Modbus RTU with CRC-16, CAN frames | Serial, CAN bus, UDP encapsulation |
| Radio / link-layer custom | Proprietary BLE advertisements, 802.15.4 vendor payloads | Radio capture, HCI logs |

### Core mental models

| Model | Implication for analysis |
|---|---|
| A stream protocol has no message boundaries of its own | TCP (RFC 9293) delivers an ordered byte stream; boundaries must come from framing inside the payload |
| A datagram protocol preserves sender boundaries, usually | UDP (RFC 768) preserves datagram boundaries, but an application may still fragment or coalesce above UDP |
| A message is not a packet | One message may span many packets; many messages may share one packet; never equate frame number with message number |
| Fields are hypotheses until varied | A constant byte is not proven to be a magic value until a differing value is observed or its absence breaks parsing |
| Length, count, and offset fields are relations, not just values | Prove a candidate by showing it predicts a boundary across many messages, not by one coincidence |
| Checksums and MACs are relations over a byte range | Prove the algorithm, the covered range, the initial value, and the byte order together |
| Encryption removes content, not metadata | Endpoints, timing, sizes, direction, and handshake fields remain observable even under TLS 1.3 (RFC 8446) |
| The client binary is a second capture | Serializers, parsers, and embedded descriptors in code often resolve ambiguities the wire alone cannot |

### Outputs of a complete engagement

| Output | Minimum content |
|---|---|
| Message catalogue | Every observed message type, direction, transport, and example frame reference |
| Layout tables | Offset, size, encoding, valid values, and confidence for every field |
| Framing rule | How a decoder finds the start and end of the next message from an arbitrary stream offset |
| State diagram | States, transitions labelled with message types, timeouts and error transitions where observed |
| Working decoder | Dissector or script that decodes held-out captures without manual edits |
| Recovered schema where applicable | `.proto` reconstruction, FileDescriptorSet, or Kaitai Struct `.ksy` that round-trips |
| Negative results | Encrypted or opaque regions, untested message types, and hypotheses explicitly rejected |

### Confidence vocabulary used throughout

| Label | Meaning |
|---|---|
| Observed | Directly present in at least one capture or artefact |
| Corroborated | Predicted correctly on held-out data or by a second independent source (code, second capture, active probe in scope) |
| Inferred | Best explanation of observed data, not yet corroborated |
| Unknown | No evidence either way; stated as unknown, never as absent |

The distinction matters because a failed fetch, a truncated capture, or a
filter that dropped traffic proves nothing about absence.

> **The principle:** Unknown is a valid finding; a fabricated certainty is not.

## When to use

| Situation | Use this skill? | First move |
|---|---|---|
| Custom TCP or UDP binary protocol with no documentation | Yes | Capture triage and clustering (Workflow Phase 1-2) |
| PCAP or PCAPNG containing an undecoded payload | Yes | Identify the last decoded layer, extract the opaque payload |
| Protobuf payload without a `.proto` file | Yes | `protoc --decode_raw`, then black-box reconstruction |
| gRPC service with no published schema | Yes | Check server reflection, then descriptor extraction, then wire inference |
| WebSocket application messages that are binary inside text/binary frames | Yes | Decode RFC 6455 framing first, then treat payload as a new protocol |
| MQTT, Modbus, DNS, or another documented protocol with a vendor extension | Yes | Decode the standard part with existing dissectors, isolate the extension |
| IoT or OT device speaking a proprietary protocol | Yes, within authorization | Prefer passive capture first; active probing only in scope |
| Malware command-and-control protocol in a lab capture | Yes, lab only | Isolated lab, no contact with live infrastructure outside scope |
| Only an HTTP API with JSON bodies and no binary layer | Usually no | Treat as API analysis; return here if a binary content type appears |
| TLS-encrypted traffic with no keys and no endpoint access | Partially | Metadata, handshake, and size/timing analysis only; state the limit plainly |
| A file format, not a network protocol | Partially | Framing, TLV, checksum, and Kaitai techniques transfer; session/state sections do not |
| Firmware image containing a protocol stack | Partially | Extract and analyse the stack statically first, then validate against captures if available |

### Trigger signals in a capture

| Signal | Likely meaning |
|---|---|
| Wireshark shows only `Data` or `TCP segment data` above TCP/UDP | No dissector claimed the payload; a custom protocol is likely |
| Repeated first bytes across messages from the same direction | Candidate magic, version, or message-type field |
| Payload lengths cluster into a few discrete values plus a variable tail | Fixed header plus variable body is likely |
| A dissector marks many frames `Malformed` after a port change | Heuristic or port-based dissection is misfiring; try Decode As |
| HTTP/2 DATA frames with `content-type: application/grpc` | gRPC; expect a 5-byte prefix before each Protobuf message |
| High-entropy payload with a low-entropy header | Header in clear, body compressed, encrypted, or both |
| Periodic small messages at a fixed interval | Keepalive, heartbeat, beacon, or polling; useful timing anchor |

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** No active step is taken before the authorization gate is recorded. Passive analysis of a capture the owner already lawfully holds, and work in a lab the owner controls, still require the scope record so that later steps do not drift beyond it.

### Authorization gate - record before any active step

| Field | Record exactly |
|---|---|
| Target | Hosts, ports, services, devices, accounts, and captures in scope, by identifier |
| Scope | Networks, VLANs, tenants, environments (lab / staging / production), and time window |
| Permission | Who authorized the work, in what role, and where that authorization is recorded |
| Permitted methods | Passive capture only, active probing, replay, fuzzing, client instrumentation - each listed separately |
| Prohibited methods | Anything explicitly excluded, for example production writes, safety-system interaction, or third-party contact |
| Data handling | How captures are stored, who may see them, redaction rules, and retention or deletion date |
| Safety constraints | For OT, medical, automotive, or radio work: the physical-safety limits and the stop conditions |
| Stop conditions | Events that halt work immediately, for example service degradation, out-of-scope traffic, or a safety alarm |

Rules that follow from the gate:

- Authorized use only: own systems, lab traffic, or engagements the owner is
  authorized for. If authorization is unclear, do passive work on already-held
  captures only and escalate the question; do not probe.
- Replay, mutation, and fuzzing are active steps. Each needs its own line in
  permitted methods; permission to observe is not permission to transmit.
- Never transmit to a third party, a production peer, or a shared service that
  is not named in the target field, even if it appears in a capture.
- OT and safety-adjacent protocols (Modbus, DNP3, S7, CAN, UDS) require an
  explicit statement that writes are either prohibited or confined to a lab
  replica. A read that changes device state is a write for this purpose.
- Radio transmission is regulated in most jurisdictions. Prefer receive-only
  capture unless transmission is explicitly authorized and lawful on that band.
- Captures routinely contain other people's traffic, credentials, and personal
  data. Minimize, redact in reports, and never widen access to a raw capture
  beyond the data-handling record.
- If a capture appears to contain live third-party credentials, malware
  infrastructure belonging to others, or evidence of a crime, stop expanding
  scope and report through the parent agent or engagement lead.

### Scope creep checks during work

| Check | Action if it fails |
|---|---|
| New host or port appears that was not in the target list | Treat as out of scope until added in writing |
| A decoded field reveals a production identifier in a lab capture | Pause, confirm the capture provenance |
| Active probing would be needed to resolve an ambiguity | Re-confirm permitted methods before sending anything |
| A tool wants to resolve names or contact a server (updates, cloud lookup) | Disable that behaviour or run offline |

## Workflow

The workflow is numbered and iterative. Later phases routinely send the
analyst back to earlier ones with a sharper question; the phase numbers give
findings a stable place to be recorded, not a claim that analysis is linear.

### Phase 0 - Intake, authorization, and artefact inventory

1. Record the authorization gate (see Authorization & scope).
2. Inventory every artefact: captures, client or server binaries, firmware,
   logs, configuration, documentation fragments, and prior notes.
3. Hash every artefact on receipt (for example SHA-256) and record the hash,
   source, capture point, clock source, and time zone where known.
4. Record capture conditions: interface, snap length, capture filter versus
   display filter, dropped-packet counters, and whether reassembly was possible.
5. Make a working copy; never analyse the only copy.
6. Note what is missing: one direction only, no session start, no key log,
   truncated packets, or a capture that begins mid-connection. Missing context
   limits which later claims are possible.

Exit criteria: scope record complete; artefact inventory with hashes exists;
known gaps are written down.

### Phase 1 - Capture triage and conversation mapping

1. Open the capture in Wireshark; record the protocol hierarchy statistics.
2. List conversations (endpoints, ports, packets, bytes, duration) and rank
   flows by byte count and by packet count separately.
3. Identify the last successfully decoded layer in each candidate flow and
   the first opaque byte after it.
4. Separate flows by direction, by peer, and by session; label client-to-server
   and server-to-client consistently from the initiator where it can be known.
5. Check for capture artefacts before interpreting anything: retransmissions,
   out-of-order segments, checksum-offload errors, and truncated frames.
6. Export per-flow payloads for offline work, preserving frame numbers so any
   byte can be traced back to its packet.

Representative triage commands (documented `tshark` behaviour: `-r` reads a
file, `-Y` is a display filter applied after dissection, `-T fields` with
repeated `-e` prints named fields, `-z` requests statistics):

```bash
tshark -r capture.pcapng -q -z io,phs
tshark -r capture.pcapng -q -z conv,tcp
tshark -r capture.pcapng -q -z conv,udp
tshark -r capture.pcapng -Y "tcp.port == 9000" -T fields -e frame.number -e ip.src -e tcp.srcport -e ip.dst -e tcp.dstport -e tcp.len -e data.len
tshark -r capture.pcapng -Y "frame.len > 0" -T fields -e frame.number -e _ws.col.Protocol -e _ws.col.Info
```

Exit criteria: candidate flows are enumerated; the opaque payload in each is
isolated; capture artefacts are distinguished from protocol behaviour.

### Phase 2 - Clustering and message boundary hypotheses

1. Reassemble streams where the transport is a stream (Follow TCP Stream in
   Wireshark, or the equivalent reassembly in tooling) and keep the raw
   per-packet view alongside it; disagreements between the two are findings.
2. For datagram transports, start from datagram payloads as candidate messages,
   then test whether a datagram ever carries more or less than one message.
3. Cluster candidate messages by length, by first bytes, by direction, and by
   position in the session (first, last, periodic, on-demand).
4. Look for the framing signal before looking for fields: a length prefix, a
   delimiter, a fixed size, a sync or magic sequence, or a lower-layer boundary.
5. Write each framing hypothesis as a rule a program could execute, with the
   evidence for and against it.
6. Test each hypothesis against the whole flow: a correct framing rule parses
   the entire stream with no leftover bytes and no overruns, or accounts for
   every exception.

Exit criteria: at least one framing hypothesis parses a complete flow, or the
reason none does is documented (for example encryption from byte zero).

### Phase 3 - Field layout inference

1. Align messages within each cluster at the hypothesized frame start.
2. Mark each byte position as constant, slowly varying, freely varying, or
   correlated with another position or with message length.
3. Identify candidate fields: magic, version, message type or opcode, sequence
   or transaction identifier, length, count, flags, address or session identifier.
4. Test endianness for every multi-byte numeric candidate in both orders;
   record which order makes values plausible (small counts, lengths that fit).
5. Test integer encodings: fixed-width, variable-length integer, BCD, packed
   bits, and text-encoded numbers are all common.
6. Isolate the payload region and repeat clustering inside it; nested structure
   (TLV, embedded message, compressed block) is expected, not exceptional.
7. Record every field in a layout table with a confidence label; leave unknown
   bytes explicitly unknown rather than assigning them to the nearest field.

Exit criteria: a layout table covers every byte of at least the common message
types, with unknowns marked and each field's evidence cited by frame numbers.

### Phase 4 - Relation discovery: lengths, counts, checksums, and integrity

1. For each candidate length field, regress its value against total message
   length, body length, and header-plus-body length across all samples.
2. For each candidate count field, test it against the number of repeated
   records that actually parse.
3. For each candidate offset field, test whether it points at a plausible
   structure boundary in every sample.
4. For trailing or header checksum candidates, brute-force the common
   algorithm families over candidate byte ranges (see Techniques) and require
   a match on every sample, not a subset.
5. Distinguish error-detection codes (CRC, additive checksum) from keyed
   integrity (HMAC, AEAD tag) by length, position, and whether any unkeyed
   algorithm reproduces it; a keyed value will not be reproduced and that
   negative result is itself a finding.
6. Record the exact relation: algorithm, parameters, covered range, initial
   value, final XOR, byte order, and the sample set it was proven on.

Exit criteria: every length, count, offset, and integrity field in the common
message types is either proven as a relation or explicitly listed as unresolved.

### Phase 5 - Semantics through controlled variation

1. List what can be varied lawfully in scope: a client setting, a filename, a
   value in a lab request, a timestamp by waiting, a sequence by repeating an action.
2. Change one input at a time and capture the resulting messages; diff against
   the baseline at byte level.
3. Map each changed byte region to the input that was varied; a region that
   changes when nothing was varied is a candidate counter, timestamp, nonce,
   or checksum.
4. Use error behaviour as evidence: a lab server's distinct responses to a
   corrupted length, a bad checksum, and an unknown type reveal which checks
   run first and what each field is used for. Active error probing requires
   the active-methods permission from Phase 0.
5. Cross-check semantics against client or server code where available:
   serializer and parser functions, string references, and logging statements.
6. Promote field names from Inferred to Corroborated only when variation or
   code evidence supports the name, not on resemblance alone.

Exit criteria: common fields have evidence-backed names and value ranges;
fields that remain opaque are listed with what variation was tried.

### Phase 6 - State machine and session reconstruction

1. Order messages within each session and label request/response pairs by
   transaction identifier, by timing, or by strict alternation, stating which.
2. Draft the minimal state diagram that explains every observed session:
   initial state, authentication or negotiation if any, ready state, teardown.
3. Mark transitions that were never observed as unobserved, not impossible.
4. Look for the session-level fields: session identifier, sequence numbers,
   retransmission or duplicate handling, heartbeat interval, and timeout behaviour.
5. Test the diagram against held-out sessions; a transition the diagram cannot
   explain is a defect in the diagram or a new message type.
6. Where active learning is in scope, consider a Mealy-machine learning setup
   (see Techniques) and record its input alphabet explicitly; where it is not
   in scope, say so and rely on passive inference only.

Exit criteria: a state diagram accounts for all observed sessions, with
unobserved transitions and timeout behaviour explicitly marked.

### Phase 7 - Serialization-layer identification

1. Test whether the payload (or a field inside it) is a known serialization:
   Protocol Buffers, MessagePack, CBOR, BSON, FlatBuffers, Thrift, ASN.1 DER,
   or a compressed or encoded form of one of these.
2. Use structural tests, not guesses: Protobuf parses as tag/length/value with
   valid wire types to the end of the buffer; MessagePack and CBOR parse by
   their leading-byte type system; DER parses as nested TLV with length forms.
3. If Protobuf is indicated, run the black-box reconstruction sub-workflow
   (Phase 8). If another format is indicated, apply its published specification.
4. Test for compression before encryption: zlib, gzip, LZ4, Snappy, and Zstandard
   each have recognizable framing or magic in their common forms, and a raw
   stream can be tested by attempting decompression at candidate offsets.
5. Test for simple transforms that are often mistaken for encryption: XOR with
   a short repeating key, byte rotation, Base64 or hex text encoding, and
   byte-order reversal. A transform is proven by a clean parse after applying it.

Exit criteria: each payload region is classified as a named serialization, a
named transform, structured-but-custom, compressed, encrypted, or unknown,
with the test that decided it recorded.

### Phase 8 - Protobuf and gRPC reconstruction (when indicated)

1. Extract raw messages with framing removed (for gRPC, remove the 5-byte
   prefix per message; for raw Protobuf streams, apply the outer framing first).
2. Run `protoc --decode_raw` on samples from each cluster to obtain field
   numbers and wire types without any schema.
3. Run a black-box decoder (blackboxprotobuf) to obtain a revisable type
   definition and to test re-encoding.
4. Check for a shortcut before inferring everything by hand: gRPC server
   reflection, embedded FileDescriptorProto in a client binary, `.proto` files
   in an artefact, or a gateway configuration that names methods.
5. Build the candidate `.proto` incrementally: field numbers and wire types
   first, then nested messages, repeated and packed fields, then type choices
   (string versus bytes versus nested message; integer flavour) from content.
6. Validate by round-trip: decode with the candidate schema, re-encode, and
   require byte equality on canonical messages, or document every difference
   (non-canonical varints and field ordering do not always round-trip).
7. For gRPC, reconstruct the service surface separately from message schemas:
   `:path` values give `/{package}.{Service}/{Method}`; call types are read
   from message counts per stream, not assumed.

Exit criteria: a `.proto` (or an explicit statement of which parts could not be
recovered) decodes held-out messages and round-trips the canonical samples.

### Phase 9 - Encryption and opacity assessment

1. Measure entropy per region (header versus body, per field where possible)
   and record the window size used; entropy is a screening signal, not a verdict.
2. Look for the cryptographic framing in the clear: TLS records, a nonce or IV
   field, a salt, a key identifier, an AEAD tag at a fixed offset, handshake messages.
3. Determine which of the lawful routes to plaintext exists in scope: endpoint
   key log (SSLKEYLOGFILE), endpoint memory or logs, a controlled proxy that
   terminates TLS, capture inside the endpoint, or no route.
4. If no route exists, complete all metadata-level work (state, sizes, timing,
   handshake analysis) and write the limit into the findings; do not speculate
   about encrypted content.
5. If a transform or weak obfuscation is suspected instead of real encryption,
   prove it by decoding (Phase 7, step 5) before claiming it.

Exit criteria: every opaque region has a stated cause (named encryption,
compression not yet decoded, or unknown) and a stated lawful route or no route.

### Phase 10 - Decoder and dissector implementation

1. Implement the decoder in the form the engagement needs: a Wireshark Lua
   dissector for interactive work, a Scapy layer for scripting and replay in
   scope, a Kaitai Struct `.ksy` for a portable specification, or a standalone
   parser in the analysis language.
2. Implement framing first, fields second, relations (length and checksum
   validation) third, and semantics (names, enums) last; a decoder that
   validates relations catches its own layout errors.
3. Handle stream realities in the dissector: partial messages, multiple
   messages per segment, and a capture that starts mid-message (see Tooling
   for the Wireshark desegmentation contract).
4. Test the decoder on the full capture set, including captures it was not
   built from; count and report parse failures by cause.
5. Version the decoder with the specification; every layout change updates both.

Exit criteria: the decoder parses held-out captures, validates relations, and
reports failures honestly rather than silently skipping bytes.

### Phase 11 - Specification, verification, and handover

1. Assemble the protocol specification from the layout tables, framing rule,
   state diagram, message catalogue, and worked examples.
2. Include at least one fully worked example per common message type: raw hex,
   field-by-field decode, and the frame numbers it came from.
3. Run the self-check at the end of this skill against the draft.
4. Record open questions, untested types, and confidence labels in the
   specification itself, not only in working notes.
5. Hand over the decoder, the specification, and the evidence index together;
   a specification without its evidence cannot be re-verified later.

Exit criteria: specification, decoder, and evidence index are consistent with
each other and with the authorization record.

## Techniques

Techniques are grouped by the question they answer. Each table names real,
sourceable variants; the notes after a table record conditions and edge cases
that decide whether the variant applies.

### Framing discovery

| Framing variant | How it is recognized | How the boundary is proven | Edge cases |
|---|---|---|---|
| Fixed-size messages | All messages in a cluster share one length | Length histogram is a single value; parsing at that stride never desynchronizes | Fixed-size records may still be batched several per datagram or segment |
| Length-prefixed | A field near the start predicts the distance to the next frame start | Candidate length predicts every next start in a long stream | Length may count header, body only, or header plus body; may include or exclude its own field and the checksum |
| Length in a lower layer only | No in-band length; datagram or record layer carries size | One datagram equals one message across all samples | TLS records, DTLS records, and IP fragmentation can all hide the true boundary |
| Delimiter-terminated | A byte or byte sequence occurs at every message end and rarely inside | Splitting on the delimiter yields uniformly parseable messages | Delimiter may be escaped or byte-stuffed inside the body (HDLC-style, COBS, SLIP-style); a raw split then fails |
| Sync or magic scanning | A rare byte sequence recurs at plausible intervals | Resynchronizing on the sequence after induced or observed desync lands on parseable frames | Magic may be short enough to occur inside payloads by chance; require a second check (length or checksum) |
| Type plus length table | Each type value has a known fixed size or its own length position | Per-type parsing consumes exactly the stream | Type field must be identified first; unknown types block full-stream parsing |
| Self-describing TLV sequence | Message is a sequence of tag-length-value records that ends when bytes run out | TLV walk ends exactly at the transport boundary for every message | Outer framing is still needed on a stream transport to know where the TLV sequence ends |
| Line-terminated text | CR, LF, or CRLF ends each message | Line split yields parseable messages | Binary payloads may be carried escaped (Base64, quoted-printable) inside a text frame |
| Timing-delimited (serial, radio) | Inter-byte or inter-frame gaps delimit messages on a bus | Gap threshold separates frames across captures at the stated baud or timing | Gap framing disappears in a reassembled capture; needs the original timed capture |

Notes:

- Always test a framing rule against the longest available stream, not a
  single message. Most wrong rules parse one message and fail on the tenth.
- A length field that is off by a constant is still a length field: record the
  constant (header size, checksum size) explicitly instead of discarding the
  candidate.
- When two framing hypotheses both parse, prefer the one that also predicts a
  second relation (checksum position or type distribution). Note the ambiguity
  in the specification if it cannot be resolved.

### Byte-level layout inference

| Method | What it does | Best for | Limits |
|---|---|---|---|
| Column analysis | Aligns same-type messages and classifies each offset as constant, varying, or correlated | Fixed-header protocols | Fails when messages of different types or lengths are mixed in one alignment |
| Length-stratified alignment | Aligns groups of equal length separately | Variable payloads with a fixed header | Needs enough samples per length group |
| Sequence alignment (Needleman-Wunsch) | Aligns messages with insertions and deletions to find conserved regions; used by Netzob for vocabulary inference | Protocols with optional fields or variable fields in the middle | Alignment parameters affect results; conserved does not automatically mean one field |
| Static or common-substring splitting | Splits messages on byte sequences shared by all samples (Netzob splitStatic) | Finding a fixed header or fixed separators | A shared substring may span a field boundary |
| Delimiter splitting | Splits on analyst-supplied delimiters (Netzob splitDelimiter) | Text-influenced and TLV-ish protocols | Only as good as the delimiter hypothesis |
| Entropy profiling per offset | Computes per-position or per-window Shannon entropy across samples | Locating counters (low, structured), nonces and encrypted regions (near 8 bits per byte) | Entropy cannot distinguish compression from encryption by itself |
| Differential analysis | Diffs captures taken while varying one controlled input | Semantics: which bytes encode which input | Requires a lawful way to vary inputs; uncontrolled captures diff everything at once |
| Frequency and distribution analysis | Histograms of values at a candidate offset | Type and enum fields (few values), flags (powers of two), booleans (0/1) | Rare message types look like noise until clustered separately |
| Correlation search | Tests each offset pair and each offset against message length for a functional relation | Length, count, checksum, and mirrored identifier fields | Correlation on few samples overfits; require many samples and a held-out test |

### Endianness, integer, and bitfield encodings

| Encoding | Recognition test | Notes |
|---|---|---|
| Big-endian (network byte order) | Multi-byte lengths and counts are plausible read most-significant byte first | Default for most IETF protocols; IP, TCP, UDP, DNS, and Modbus TCP fields are big-endian |
| Little-endian | Values are plausible read least-significant byte first | Common in protocols designed on x86 hosts, in Protobuf fixed-width fields, and in many vendor and ICS protocols |
| Mixed endianness | Header parses one way, payload another; or 16-bit words are swapped inside 32-bit fields | Occurs in real protocols (word-swapped float representations in some Modbus devices are a documented practitioner example); test per field, not per protocol |
| Base-128 varint (Protobuf style) | Each byte contributes 7 bits, high bit is a continuation flag, little-endian group order | Protobuf encoding specification; a varint longer than 10 bytes is malformed for a 64-bit value |
| LEB128 (unsigned and signed) | Same 7-bit grouping as above; signed form sign-extends from the final group | Used in DWARF, WebAssembly, and some custom protocols; distinguish from Protobuf varint by context |
| QUIC variable-length integer | Top two bits of the first byte select a 1, 2, 4, or 8-byte encoding (RFC 9000, Section 16) | Values are 6, 14, 30, or 62 bits; non-minimal encodings are legal and can fingerprint an implementation |
| MQTT Variable Byte Integer | 7 bits per byte, continuation bit, up to 4 bytes, maximum 268,435,455 (MQTT 5.0 specification, Remaining Length) | Same shape as a varint but with a 4-byte cap defined by the specification |
| ZigZag encoding | Signed values map to unsigned as 0, -1, 1, -2, 2 becoming 0, 1, 2, 3, 4 before varint encoding | Protobuf `sint32` and `sint64`; a small-magnitude signed field that varint-decodes to alternating parity is a candidate |
| BCD | Each nibble holds a decimal digit; byte values never contain nibbles A-F | Common in telephony, time, and legacy ICS fields; a byte such as 0x99 is a strong hint |
| Packed bitfields and flags | Individual bits vary independently across samples | Test each bit separately; reserved bits are constant in captures but must be recorded as reserved, not ignored |
| Fixed-point | Integer value scales by a constant factor to give the physical value | Found by controlled variation against a known physical or displayed value |
| IEEE 754 float (32 or 64 bit) | 4 or 8-byte field whose big- or little-endian float reading is in a plausible range | Test both orders and both widths; NaN and infinity patterns in random data are a warning against overfitting |
| Text-encoded numbers | ASCII digits, optionally signed or decimal-pointed, often delimited | Length varies with magnitude, which distinguishes text numbers from fixed-width binary |

### Length, count, and offset relations

| Relation variant | Definition | Test |
|---|---|---|
| Length includes header and body | Value equals total message bytes | Value minus observed total is zero for all samples |
| Length is body only | Value equals bytes after the header | Value plus header size equals total for all samples |
| Length excludes its own field and checksum | Value equals total minus those parts | Constant difference equals the excluded parts |
| Length is in words or units | Value equals total divided by 2, 4, or another unit | Ratio is constant and integral for all samples (compare the IPv4 header length field, which counts 32-bit words in RFC 791) |
| Length is remaining length | Value equals bytes after the length field itself | MQTT Remaining Length semantics are exactly this; test from the end of the length field |
| Count of records follows | Value equals the number of repeated records that parse | Parse succeeds consuming exactly the stream for every sample (compare DNS QDCOUNT, ANCOUNT, NSCOUNT, ARCOUNT in RFC 1035) |
| Count is count minus one | Stored value is one less than the true count | Off-by-one is constant across samples including a one-record and a zero-record case if observable |
| Offset is absolute | Value is a byte offset from message start | Pointed-to bytes form a plausible structure in every sample |
| Offset is relative | Value is added to the position of the offset field or to a base field | Test each plausible base; relative offsets are common in file-like and firmware-update protocols |
| Length is implicit in type | No length field; size is fixed per type value | Per-type size table consumes the stream exactly |

### Checksums, CRCs, and integrity values

| Algorithm family | Typical size and position | Identifying properties | Anchors |
|---|---|---|---|
| Additive byte or word sum | 1-2 bytes, often trailing | Recomputing a simple sum (sometimes ones-complement) over a range matches | Internet checksum: 16-bit ones-complement sum, RFC 1071; used in IPv4, TCP, UDP headers |
| XOR checksum | 1 byte, trailing | XOR of all covered bytes (sometimes with an initial constant) matches | Common in serial protocols and vendor formats; NMEA 0183 uses an XOR checksum between delimiters |
| CRC-8 | 1 byte | Polynomial division remainder; many named parameter sets exist | Parameter catalogues such as RevEng CRC Catalogue list named variants; a match must state polynomial, init, reflection, and final XOR |
| CRC-16 family | 2 bytes, trailing or in header | Variants include CRC-16/MODBUS (polynomial 0x8005 reflected as 0xA001, init 0xFFFF) and CRC-16/CCITT-FALSE (polynomial 0x1021, init 0xFFFF, no reflection) | Modbus RTU framing depends on CRC-16/MODBUS; naming the family without parameters is not a proof |
| CRC-32 (IEEE 802.3) | 4 bytes | Reflected polynomial 0xEDB88320 (normal form 0x04C11DB7) | Ethernet frame check sequence, ZIP, gzip, PNG |
| CRC-32C (Castagnoli) | 4 bytes | Reflected polynomial 0x82F63B78 | iSCSI, SCTP (RFC 9260 uses CRC-32c), ext4; not interchangeable with CRC-32 despite the same size |
| Fletcher checksum | 2 or 4 bytes | Two running sums, so byte order affects the result, unlike a plain sum | Defined for OSI transport; also appears in some vendor protocols |
| Adler-32 | 4 bytes | Fletcher-style sums modulo 65521, initial A value 1 | zlib header format (RFC 1950) |
| LRC (longitudinal redundancy) | 1 byte | Twos-complement of the sum of covered bytes | Modbus ASCII mode uses an LRC |
| HMAC or other MAC | Commonly 8-32 bytes, often trailing | No unkeyed computation reproduces it; length and position are stable | A MAC is keyed by design (HMAC, RFC 2104); failure to brute-force it is expected, not a gap in effort |
| AEAD tag | Commonly 8-16 bytes at the end of an encrypted body | Body is high entropy and the tag verifies only with the key | TLS 1.3 records and QUIC packets use AEAD; the tag is not a checksum and cannot be validated without keys |

Brute-force discipline for checksums:

| Step | Rule |
|---|---|
| Fix the covered range first | Try header-only, body-only, header-plus-body, and all-but-the-checksum-field ranges as separate hypotheses |
| Fix byte order separately | A CRC computed correctly but stored in the other byte order looks like a total failure |
| Search named parameter sets before generic search | Named CRC parameter sets cover the overwhelming majority of real protocols |
| Require a match on every sample | A checksum that matches 90 percent of samples is the wrong algorithm, the wrong range, or evidence of two message families being mixed |
| Record all parameters | Algorithm name alone is not reproducible; polynomial, init, input and output reflection, final XOR, covered range, and stored byte order are the finding |
| Treat a non-matching residue as data | Some protocols store a value that makes the whole-message CRC a fixed residue (for CRC-32 the residue is constant); test for a constant residue as well as for a zero or stored-value match |

### Message-type and opcode discovery

| Method | Procedure | Pitfall |
|---|---|---|
| Value census | Histogram the candidate type offset across all messages, split by direction | A length or counter byte can produce a similar histogram; confirm by parsing the rest of the message per type |
| Request/response pairing | Pair messages by session order and timing; requests and responses often share a type space with a flag or offset difference | Some protocols use unrelated type values for responses; pairing by transaction identifier is stronger evidence |
| Error elicitation (active, in scope only) | Send an unknown type value to a lab endpoint and observe whether the error differs from a malformed-message error | Never on production or third-party systems; a distinct error proves the type is dispatched, not what a valid message looks like |
| Client dispatch code | Locate the switch, table, or handler registration keyed by the type value in the client binary | Handler names in code are strong semantic evidence; record the function or string reference |
| Exception or status bit patterns | In Modbus, an exception response sets the function code's high bit (function code plus 0x80) and appends an exception code | The same high-bit convention appears in other protocols but must be observed, not assumed |

Worked anchor - Modbus TCP (Modbus Application Protocol Specification):

| Field | Size | Value or meaning |
|---|---|---|
| MBAP transaction identifier | 2 bytes, big-endian | Pairs request and response; chosen by the client |
| MBAP protocol identifier | 2 bytes | 0 for Modbus |
| MBAP length | 2 bytes, big-endian | Bytes following this field: unit identifier plus PDU |
| MBAP unit identifier | 1 byte | Device behind a gateway; often 0xFF on direct TCP |
| PDU function code | 1 byte | 0x01 Read Coils, 0x02 Read Discrete Inputs, 0x03 Read Holding Registers, 0x04 Read Input Registers, 0x05 Write Single Coil, 0x06 Write Single Register, 0x0F Write Multiple Coils, 0x10 Write Multiple Registers |
| PDU data | Variable | Interpreted entirely by the function code; addresses in the PDU are zero-based while documentation notation such as 40001 is one-based by convention |

Worked anchor - DNS (RFC 1035):

| Field | Size | Meaning |
|---|---|---|
| Header | 12 bytes | ID (16 bits), flags including QR, Opcode, AA, TC, RD, RA, RCODE, then QDCOUNT, ANCOUNT, NSCOUNT, ARCOUNT (16 bits each) |
| Question section | Variable | QNAME as a sequence of length-prefixed labels ending in a zero byte, QTYPE, QCLASS |
| Answer, Authority, Additional | Variable | Resource records: NAME, TYPE, CLASS, TTL (32 bits), RDLENGTH, RDATA |
| Name compression | 2 bytes where used | A pointer with top two bits set (0xC0 mask) gives a 14-bit offset to a prior name; loops and out-of-range pointers are parser hazards |

### Sequence, session, and timing fields

| Field kind | Recognition | Validation |
|---|---|---|
| Sequence number | Increases by a constant step per message in one direction | Check step, wrap modulus (8, 16, 32, or 64 bit), and whether retransmissions reuse a value |
| Transaction or request identifier | A response carries the same value as its request | Pairing succeeds across interleaved requests on one connection |
| Session identifier | Constant within a session, differs across sessions | Compare across sessions from the same and different clients |
| Timestamp | Value correlates with capture time under some epoch and unit | Test epoch candidates (Unix seconds, milliseconds, microseconds; Windows FILETIME; GPS and TAI variants in specialized protocols) and both byte orders |
| Tick or uptime counter | Starts near zero at session or device start and increases monotonically | Correlate with session start rather than wall clock |
| Nonce or random identifier | High entropy, never repeats, no correlation with time or order | Confirm non-repetition over a large sample; a nonce mislabelled as a counter breaks replay reasoning |
| Acknowledgement number | Mirrors a peer sequence value, possibly plus a length | Test equality against the peer's sequence and against sequence plus payload length (TCP acknowledgement semantics in RFC 9293 are the reference model) |

### State machine inference

| Approach | How it works | When it fits | Status |
|---|---|---|---|
| Passive trace generalization | Build the minimal diagram consistent with observed sessions; merge states that are never distinguished by future behaviour | Always available from captures | Proven in practice; completeness is bounded by capture coverage |
| Clustering by session phase | Label messages by position (first exchange, steady state, last exchange) and infer phases | Protocols with a clear handshake and teardown | Proven; can mistake optional exchanges for states |
| Netzob grammar inference | Combines vocabulary inference with transition modelling from traces, with optional active queries | Custom protocols with captures plus a lab endpoint | Established open-source approach; results need analyst correction |
| Active automata learning (L* family) | A learner asks membership queries (inputs) and equivalence queries against the system under learning and builds a Mealy machine; LearnLib implements L*, TTT, and related algorithms | Lab endpoint that can be reset reliably and queried many times within scope | Proven in published research on real implementations including TLS, TCP, BLE, and NFC case studies; query cost and reset reliability are the practical limits |
| AALpy-based learning | Python automata-learning library supporting active and passive learning of Mealy, Moore, and stochastic models | Scripted lab work where a Python harness is preferred | Established tooling in the automata-learning community |
| Differential state comparison | Learn or infer models of two implementations or versions and diff the diagrams | Conformance and regression questions | Proven research technique; differences need triage into bugs versus legitimate variation |
| Timing-augmented learning | Extends Mealy learning with a timer model (for example Mealy machines with one timer) | Protocols where timeouts drive transitions | Research-stage for general use; timeouts are otherwise recorded manually |

State inference pitfalls:

| Pitfall | Consequence | Mitigation |
|---|---|---|
| Data values mistaken for states | Diagram explodes with one state per identifier value | Abstract data fields out of the input alphabet before learning or diagramming |
| No reliable reset | Active learning queries contaminate each other | Require a reset procedure and verify it returns the system to its initial observable state |
| Hidden state (counters, rate limits) | Same input yields different outputs late in a session | Bound session length, record counters, and treat divergence as a finding |
| Timers not modelled | A transition appears nondeterministic | Record inter-message timing; test whether waiting changes the response |
| Incomplete alphabet | Learned model is correct only for tested inputs | State the alphabet explicitly in the specification; untested inputs are unobserved transitions |

### Serialization format identification

| Format | Structural signature | Decoder without a schema | Schema recovery route |
|---|---|---|---|
| Protocol Buffers | Tag varints with wire types 0, 1, 2, 5 (3 and 4 are deprecated group markers); parses to end of buffer | `protoc --decode_raw`; blackboxprotobuf; protobuf-inspector | Wire inference, embedded descriptors, reflection (see dedicated section) |
| MessagePack | Leading byte encodes type and small values (fixint, fixmap, fixarray, fixstr families) | MessagePack tooling in most languages decodes without a schema | Schema is inferred from field names inside maps where present |
| CBOR (RFC 8949) | Major type in top 3 bits of the initial byte, followed by an argument | CBOR diagnostic tooling decodes without a schema | Similar to MessagePack; maps often carry text keys |
| BSON | Document is int32 length, sequence of element type byte plus cstring name plus value, trailing zero | BSON libraries decode without a schema | Field names are on the wire, so recovery is mostly naming |
| FlatBuffers | Little-endian offsets relative to their own position; a vtable describes fields; root offset in first 4 bytes | FlatBuffers tooling needs a schema for names but the buffer can be walked structurally | Harder black-box than Protobuf because field names and types are not on the wire; client code or a `.fbs` artefact is usually required |
| Thrift (binary protocol) | Message begins with a versioned header in the common form; fields carry type byte plus field identifier | Thrift tooling and generic parsers can walk the structure | Field names are not on the wire in binary protocol; compact protocol uses varints and short type codes |
| ASN.1 DER | Nested TLV: tag byte(s), length in short or long form, value; lengths are definite in DER | ASN.1 decoders and generic TLV walkers | A module definition gives names; without it, tags and structure are still recoverable |
| JSON, with binary framing | Text payload inside a length or delimiter frame | Direct text parsing | Names are on the wire |
| Custom TLV | Tag and length widths are fixed by the vendor protocol | Write a walker once tag and length widths and endianness are hypothesized | The walker succeeding to the exact end of every message is the proof |

### Protobuf black-box reconstruction in depth

Protobuf wire format essentials (Protocol Buffers encoding specification):

| Wire type | Name | Used for | Payload form |
|---|---|---|---|
| 0 | VARINT | int32, int64, uint32, uint64, sint32, sint64, bool, enum | Base-128 varint, 1-10 bytes |
| 1 | I64 | fixed64, sfixed64, double | 8 bytes, little-endian |
| 2 | LEN | string, bytes, embedded messages, packed repeated fields | Varint length followed by that many bytes |
| 3 | SGROUP | Deprecated group start (proto2) | Records until the matching EGROUP tag |
| 4 | EGROUP | Deprecated group end (proto2) | No payload |
| 5 | I32 | fixed32, sfixed32, float | 4 bytes, little-endian |

Tag decoding: each record begins with a varint tag equal to
`(field_number << 3) | wire_type`. The low three bits are the wire type; the
remaining bits are the field number. Field numbers 1-15 encode in a one-byte
tag with any wire type, which is why schemas assign them to frequent fields.
Field number 0 is invalid. The maximum field number is 2^29 - 1. Reserved
field-number ranges in a schema (19000-19999 are reserved by Protobuf itself
for its own implementation) must not be assigned when reconstructing.

Reconstruction procedure:

| Step | Action | Decision being made |
|---|---|---|
| 1 | Decode many samples with `protoc --decode_raw` and tabulate field numbers per cluster | Which fields exist, how often, and in which message types |
| 2 | For each LEN field, test three readings: UTF-8 string, nested message, and packed repeated field | String if valid UTF-8 and printable across samples; nested if it parses as Protobuf to its exact end repeatedly; packed if it parses as a sequence of one wire type |
| 3 | For each VARINT field, examine value distribution | Small range suggests bool or enum; monotonic values suggest a counter or timestamp; alternating parity on small magnitudes suggests ZigZag (`sint`) |
| 4 | For I32 and I64 fields, test float and double readings against plausible ranges | A sensor-like range under one byte order corroborates float or double; implausible magnitudes in both orders suggest fixed-width integers |
| 5 | Identify repeated fields by multiple occurrences of one field number in a single message | Distinguish true repeated fields from a field that appears once per nested record |
| 6 | Correlate fields across request and response clusters | Shared nested types can be factored into one message definition |
| 7 | Name fields last, from controlled variation or client code | Names are semantics; numbers and types are wire facts and are recorded first |
| 8 | Validate with blackboxprotobuf typedef correction and re-encoding, then with a compiled candidate schema | Round-trip on canonical samples is the acceptance test |

Ambiguities that wire data alone cannot resolve - state them, do not hide them:

| Ambiguity | Why it is ambiguous | What resolves it |
|---|---|---|
| string versus bytes | Both are wire type 2 with arbitrary bytes | UTF-8 validity across many samples; client code; a field that is sometimes invalid UTF-8 is bytes |
| bytes versus embedded message | A byte string may coincidentally parse as a message once | Repeated exact-end parses across many samples of varying length |
| int32 versus int64 versus uint versus enum | All are wire type 0 | Value range, negative-value encoding length (a negative int32 or int64 costs 10 bytes), and semantics |
| sint versus plain varint | Both are wire type 0 | Distribution of small values under both decodings plus semantics |
| fixed32 versus float | Both are wire type 5 | Plausibility of float readings across samples |
| packed repeated versus bytes | A packed field is a LEN field whose content is a run of one wire type | Content parses as packed repeatedly and the element type is consistent |
| Field is a map entry | Map fields are repeated nested messages with key field 1 and value field 2 | Recognize the two-field nested pattern with a scalar key |

Tool notes for this sub-technique are in Tooling (protoc, blackboxprotobuf,
protobuf-inspector, protodump, pbtk, prototools). A GreHack 2026 practitioner
talk on prototools usefully contrasts them: `protoc --decode_raw` decodes but
cannot re-encode a modified message; blackboxprotobuf guesses types per
message and does not match a blob against a corpus of recovered descriptors;
descriptor-extraction tools recover exact schemas when a binary embeds them.
Those limits decide which tool fits which step; none of them recovers field
names, which are never on the wire.

### gRPC surface reconstruction

gRPC essentials (gRPC over HTTP/2 protocol specification):

| Element | Wire fact |
|---|---|
| Transport | HTTP/2 (RFC 9113) over TCP, usually with TLS (h2) or cleartext in controlled environments (h2c) |
| Call mapping | One gRPC call is one HTTP/2 stream |
| Method path | `:path` pseudo-header is `/{package}.{Service}/{Method}` (package may be empty) |
| Content type | `content-type: application/grpc` (variants include `application/grpc+json` and gRPC-Web content types) |
| Message framing | Each message is a 5-byte prefix - 1 byte compressed flag (0 or 1) plus 4-byte big-endian message length - followed by the Protobuf message |
| Trailers | `grpc-status` (0 is success) and optional percent-encoded `grpc-message` arrive as HTTP/2 trailers; a response with trailers and no DATA is a Trailers-Only response |
| Call types | Unary, server streaming, client streaming, bidirectional streaming - distinguished by message counts per direction on the stream |
| Deadlines | `grpc-timeout` header uses a value plus unit suffix (H, M, S, m, u, n) per the specification |

Reconstruction routes, cheapest first:

| Route | How | When it works | Caveat |
|---|---|---|---|
| Server reflection | Query the reflection service with grpcurl (`list`, `describe`) | Reflection is enabled on the server | Reflection on an internet-facing service is itself a finding to report; use only within scope |
| Embedded descriptors | Extract serialized FileDescriptorProto from a client binary (protodump scans for `.proto` names; pbtk recovers definitions from binaries) | A client or server binary is available | Descriptor gives the exact schema; confirm its version matches the deployed service |
| Protoset capture | Save a FileDescriptorSet via tooling (for example grpcurl protoset output) and decode it with protoc | Reflection or a descriptor source is available | A protoset is a binary Protobuf of descriptor.proto; treat it as a schema artefact, not as traffic |
| Gateway or proxy artefacts | OpenAPI or gateway configuration generated from the same `.proto` | A gRPC gateway is deployed | Names may be transcoded; verify against wire data |
| Wire inference | Apply the Protobuf reconstruction procedure to DATA frame payloads after removing the 5-byte prefix | No schema source exists | Method names come from `:path`; message names never appear on the wire |

HTTP/2 layer facts needed to reach the gRPC payload (RFC 9113):

| Fact | Detail |
|---|---|
| Connection preface | Client begins with the 24-byte sequence `PRI * HTTP/2.0` followed by CRLF sequences as specified, then a SETTINGS frame |
| Frame header | 9 bytes: 24-bit length, 8-bit type, 8-bit flags, 1 reserved bit plus 31-bit stream identifier |
| Frame types | DATA 0x0, HEADERS 0x1, PRIORITY 0x2 (deprecated semantics), RST_STREAM 0x3, SETTINGS 0x4, PUSH_PROMISE 0x5, PING 0x6, GOAWAY 0x7, WINDOW_UPDATE 0x8, CONTINUATION 0x9 |
| Header compression | HPACK (RFC 7541); Wireshark and tshark decode it when the full connection, including its dynamic table history, is captured |
| Stream identifiers | Client-initiated streams are odd, server-initiated are even, 0 is connection-level |
| Practical limit | A capture that starts mid-connection may not decode HPACK or flow-control state correctly; note it as a capture gap |

### WebSocket payload analysis

WebSocket framing (RFC 6455, Section 5):

| Field | Size | Meaning |
|---|---|---|
| FIN | 1 bit | Final fragment of a message; 0 means continuation frames follow |
| RSV1-RSV3 | 1 bit each | Reserved; must be 0 unless an extension was negotiated |
| Opcode | 4 bits | 0x0 continuation, 0x1 text, 0x2 binary, 0x8 close, 0x9 ping, 0xA pong; 0x3-0x7 and 0xB-0xF are reserved |
| MASK | 1 bit | Whether a masking key is present; client-to-server frames must be masked, server-to-client frames must not be |
| Payload length | 7 bits, plus optional 16-bit or 64-bit form | Values 0-125 are the length; 126 means a 16-bit length follows; 127 means a 64-bit length follows (most significant bit must be 0) |
| Masking key | 4 bytes, if MASK is set | Payload byte i is XORed with key byte i mod 4; masking is obfuscation against intermediary misparsing, not encryption |
| Control frame rules | - | Control frames must not be fragmented and must have payloads of 125 bytes or fewer; they may interleave between fragments |

Analysis notes: reassemble fragmented messages before analysing the payload;
decode the close code (first two payload bytes of a close frame) separately
from application data; a binary WebSocket payload is a new protocol problem
and returns to Phase 2 with the message already framed.

### MQTT as a worked TLV-adjacent example

MQTT (OASIS MQTT 5.0; 3.1.1 is the earlier widely deployed version):

| Element | Fact |
|---|---|
| Packet structure | Fixed header, variable header (present in some packet types), payload (present in some packet types) |
| Fixed header byte 1 | High 4 bits are the packet type; low 4 bits are flags specific to the type (for PUBLISH: DUP, QoS level, RETAIN) |
| Packet types | CONNECT 1, CONNACK 2, PUBLISH 3, PUBACK 4, PUBREC 5, PUBREL 6, PUBCOMP 7, SUBSCRIBE 8, SUBACK 9, UNSUBSCRIBE 10, UNSUBACK 11, PINGREQ 12, PINGRESP 13, DISCONNECT 14, AUTH 15 (5.0) |
| Remaining Length | Variable Byte Integer starting at byte 2; counts variable header plus payload; maximum 268,435,455 |
| Packet Identifier | 2-byte integer in the variable header of packet types that require one (QoS above 0 and acknowledgement and subscription types) |
| CONNECT variable header | Protocol Name (length-prefixed `MQTT`), Protocol Level (4 for 3.1.1, 5 for 5.0), Connect Flags, Keep Alive; 5.0 adds a Properties field |
| Properties (5.0) | Length-prefixed sequence of property identifier (Variable Byte Integer) plus value; a second TLV system inside the first |

MQTT is useful training data for custom protocols because it combines a type
field, type-specific flags, a variable-length length field, an optional
identifier field whose presence depends on other fields, and (in 5.0) a nested
property TLV - all in a published specification that a reconstruction can be
checked against.

### Compression identification

| Format | Signature or test | Notes |
|---|---|---|
| zlib (RFC 1950) | First byte commonly 0x78; 2-byte header plus Adler-32 trailer | The header's compression method and flags are defined fields, not magic in the strict sense |
| gzip (RFC 1952) | Magic 0x1F 0x8B, compression method 0x08 | Header may carry optional filename and extra fields |
| Raw DEFLATE (RFC 1951) | No header; trial decompression is the test | Easily confused with random data until a trial succeeds |
| LZ4 frame | Frame magic 0x184D2204 (little-endian bytes 04 22 4D 18) | Block-level LZ4 has no magic; context decides |
| Snappy framing | Stream identifier chunk begins with `ff 06 00 00 73 4E 61 50 70 59` (`sNaPpY`) | Raw Snappy blocks start with a varint uncompressed length |
| Zstandard | Frame magic 0x184D2A5E (little-endian bytes 28 B5 2F FD) | Skippable frames have their own magic range |
| Brotli | No magic; trial decompression only | Common in HTTP content encoding, rare in custom protocols |
| Vendor or raw LZ77 variants | No reliable signature | Trial with candidate algorithms at candidate offsets; a clean parse of the decompressed output is the proof |

Rules: attempt decompression at every plausible field boundary, not only at
the payload start; a compressed field may sit after a clear header. Record the
exact algorithm and framing, because raw and framed forms of one algorithm are
not interchangeable.

### Encryption identification and its limits

| Observation | Supports | Does not prove |
|---|---|---|
| Sustained entropy near 8 bits per byte with no compression signature and no successful decompression trial | Encrypted or well-compressed data | Which cipher, mode, or key length is used |
| TLS record header pattern (content type byte 20-23, legacy version bytes, 2-byte length) at a stream start | TLS, with version and record sizes readable | Anything about the plaintext |
| A clear handshake followed by opaque records | A negotiated encrypted session (TLS, SSH, QUIC, WireGuard-style, or custom) | That the handshake itself was correctly identified without checking its fields |
| Fixed-size trailing field after a high-entropy body, with a nonce-like field in the header | AEAD construction is plausible | That the trailing field is a tag rather than a MAC or padding |
| Lengths that are multiples of 16 after a header | A block cipher mode is one possibility | ECB specifically; padding and framing also produce multiples |
| Repeated identical plaintext blocks producing identical ciphertext blocks | ECB or a deterministic construction, if plaintext repetition is independently known | Anything when plaintext repetition is only guessed |

Hard limits, stated plainly:

- Modern AEAD and TLS 1.3 (RFC 8446) traffic cannot be decrypted from a
  capture alone. Forward secrecy is mandatory in TLS 1.3; a server's private
  RSA key does not decrypt TLS 1.3 sessions, and it never decrypted sessions
  using ephemeral Diffie-Hellman in TLS 1.2 either.
- The lawful routes to plaintext are endpoint cooperation: a key log file in
  NSS format written via SSLKEYLOGFILE by a supporting client (browsers,
  curl, and other NSS, OpenSSL, or BoringSSL based programs), keys embedded
  in a pcapng by the capturing endpoint, a controlled TLS-terminating proxy,
  endpoint logs or memory, or instrumentation of an owned client (for example
  friTap-style Frida hooking of TLS libraries on a device in scope).
- Metadata analysis remains valid and often sufficient for the state machine:
  endpoints, ports, timing, record and message sizes, direction changes,
  handshake fields that remain in clear (TLS ClientHello including SNI unless
  Encrypted ClientHello is used, ALPN), and QUIC connection identifiers.
- QUIC (RFC 9000, RFC 9001) encrypts most transport metadata as well as
  payload; Initial packets are protected with keys derived from the connection
  ID and a published salt, so they are decryptable by any observer by design,
  while 1-RTT packets require session secrets.
- Entropy thresholds are heuristics. As binwalk's documentation and the
  firmware-analysis literature both note, compressed and encrypted data are
  both near-maximal entropy; anyone claiming entropy alone distinguishes them
  is overstating the method.
- Never report guessed plaintext, a guessed cipher, or a guessed key as a
  finding. Report the observation, the test performed, and the limit.

### Active techniques (only within the active-methods permission)

| Technique | Purpose in reconstruction | Guardrails |
|---|---|---|
| Replay of a captured message | Confirm framing, state preconditions, and whether identifiers or counters are validated | Lab or explicitly in-scope target only; replay can trigger real actions (writes, purchases, actuation) - assess the message semantics first |
| Single-field mutation | Locate checksum coverage, length validation order, and type dispatch by changing one field at a time | One variable per test; record the exact mutation and response; stop on any sign of instability |
| Differential probing | Send two requests differing in one input to map a field's semantics | Same guardrails as controlled variation in Phase 5 |
| Generation-based fuzzing with a reconstructed model (boofuzz) | Test parser robustness of a lab endpoint once a message model exists | Isolated lab, target reset and monitoring in place, rate limits, and a stop condition; fuzzing is destructive testing, not observation |
| State learning queries (LearnLib, AALpy) | Infer a Mealy model systematically | Requires many queries and reliable resets; agree query volume in scope first |

### Cross-source syntheses (combined chains no single source contains)

| Chain | Steps combined | Why the combination matters |
|---|---|---|
| Entropy-guided Protobuf triage | Per-region entropy profiling, then `protoc --decode_raw` only on low-entropy regions, then compression trials on high-entropy LEN fields | Avoids the common error of declaring a whole message encrypted when only one field is compressed or encrypted |
| Alignment plus relation search | Needleman-Wunsch alignment (Netzob vocabulary inference) to propose field boundaries, then automated length and CRC relation search restricted to those boundaries | Alignment alone over-segments; relation proof alone needs candidate boundaries; together they converge far faster |
| Reflection-to-dissector pipeline | gRPC reflection or descriptor extraction to get an exact schema, then generation of a Wireshark dissector or Scapy layer from that schema, validated against captures the schema did not come from | A recovered schema is a hypothesis about the deployed service until it decodes independent traffic |
| State learning seeded by passive inference | Passive state diagram from captures becomes the expected model that bounds active learning queries (alphabet, reset checks, equivalence tests) | Pure active learning wastes queries rediscovering the handshake; pure passive inference cannot prove unobserved transitions are impossible |
| Checksum-first resynchronization | Once a CRC relation is proven, use CRC validation as the oracle to rescan a desynchronized or damaged stream for the next valid frame | Turns a checksum from a descriptive finding into a framing tool for corrupted captures, damaged firmware dumps, and bus logs with dropped bytes |
| Key-log plus custom dissector | SSLKEYLOGFILE decryption in Wireshark exposes the inner protocol, whose custom dissector then runs on the decrypted stream | Neither step alone suffices for a custom protocol carried inside TLS, which is now the common case |

## Tooling

> [!TIP]
> All tool behaviour below is documented behaviour of the named tool. Versions change flags occasionally; check the local manual page or `--help` output for the installed version before relying on a flag in a script that must be reproduced by others.

### Capture and dissection: Wireshark and tshark

| Capability | Documented behaviour | Use in this skill |
|---|---|---|
| Wireshark GUI dissection | Applies dissectors by port, by heuristic, and via Decode As; shows the protocol tree, byte highlighting per field, stream following, and reassembly | Primary interactive environment for Phases 1-3 |
| `tshark -r <file>` | Reads a capture file (pcap or pcapng) instead of capturing live | All scripted extraction starts here |
| `tshark -i <interface>` | Captures live; requires capture permission | Only where live capture is in scope |
| Capture filter `-f` | libpcap/BPF syntax, applied before dissection; can only match low-level structure | Limit live capture volume; never use it as an analysis filter |
| Display filter `-Y` | Wireshark display-filter syntax, applied after dissection; can reference any dissected field | Analysis filtering in scripts and in the GUI filter bar |
| Read filter `-R` | Display-filter syntax applied on the first pass; requires two-pass mode `-2` | Narrowing very large files before a second-pass operation |
| `-T fields` with `-e <field>` | Prints one line per packet with the named fields as columns; repeat `-e` for more columns; `-E` controls header, separator, occurrence, and quoting | Turning a capture into a table for clustering and statistics |
| `-T json` and `-T ek` | Full dissection as JSON, or line-delimited JSON (ek) for streaming consumers | Feeding dissections into analysis code |
| `-T pdml` | Full dissection as XML | Rarely needed; useful when a consumer requires XML |
| `-z` statistics | Conversation, endpoint, protocol hierarchy, and many protocol-specific statistics (`-q` suppresses per-packet output) | Phase 1 triage (`io,phs`, `conv,tcp`, `conv,udp`, `endpoints`) |
| `-d <layer>==<selector>,<protocol>` | Decode As on the command line, for example forcing a TCP port to a chosen dissector | Testing whether a known dissector explains an opaque payload |
| `--export-objects` | Carves transferred objects for supported protocols (HTTP, SMB, DICOM, IMF, and others depending on version) | Recovering files or embedded payloads carried by a known outer protocol |
| `-o <pref>:<value>` | Sets a protocol preference, for example `tls.keylog_file:<path>` | Scripted TLS decryption and dissector configuration |
| `--disable-protocol <name>` | Disables a named dissector for the run | Working around a crashing or misfiring dissector on hostile or malformed captures (see Defence notes) |
| `tshark -G fields` | Lists all registered field names and types | Discovering the exact field names for `-e` and for filters |
| Follow Stream | Reassembles and displays one TCP, UDP, TLS, HTTP, or other stream's payload in order | Message-boundary work in Phase 2 |
| TLS key log preference | `tls.keylog_file` points Wireshark at an NSS-format key log; secrets may also be embedded in a pcapng file | Decryption route in Phase 9 when a key log lawfully exists |

Safety note on the tool itself: Wireshark dissectors are parsers of untrusted
input and have a long public history of dissector vulnerabilities - for
example CVE-2023-0666, a heap-based buffer overflow (CWE-122, CWE-787) in the
RTPS dissector fixed in Wireshark 4.0.6 (advisory wnpa-sec-2023-18), and
CVE-2017-13766, an out-of-bounds write in the Profinet I/O dissector. Treat
untrusted captures as hostile: keep Wireshark patched, consider disabling an
irrelevant dissector that crashes on a capture, and prefer analysing a copy in
a lab environment. The pattern in these records is consistent - a dissector
trusted a length or field value from the wire - which is also the pattern to
look for in the target protocol's own parsers.

### Wireshark Lua dissectors

Documented Lua API facts (Wireshark Developer's Guide, Lua support):

| API element | Behaviour |
|---|---|
| `Proto(name, description)` | Creates a protocol object; the name is the filter prefix |
| `ProtoField` constructors | Define typed, filterable fields (for example uint8, uint16, string, bytes, bool) shown in the protocol tree |
| `proto.dissector` function | Called with a Tvb (byte buffer), a Pinfo (packet information), and a TreeItem; adds fields to the tree |
| `DissectorTable.get("tcp.port")` and similar | Retrieves a dissector table so the new dissector can be registered for a port, or so it can hand off to another dissector |
| `Dissector.get(name)` | Retrieves an existing dissector to call on a sub-buffer (for example handing a payload to a Protobuf or data dissector) |
| Heuristic dissectors | A protocol can register a heuristic on a table (for example `tcp` heuristic dissectors) for protocols without a fixed port |
| Post-dissectors | A protocol can register to run after all other dissection, for cross-cutting extraction |
| `pinfo.desegment_len` and `pinfo.desegment_offset` | The TCP desegmentation contract: when a dissector needs more bytes, it sets how many more are needed (or the special value meaning one more segment) and the offset to resume from, and returns without dissecting |

Dissector authoring rules drawn from the Wireshark Lua dissector documentation:

| Rule | Reason |
|---|---|
| Check the buffer length before every field read | A truncated or mid-stream capture must not make the dissector error on every packet |
| Return 0 if the buffer is clearly not this protocol (heuristic case) | Allows other heuristic dissectors to try |
| Handle three segment shapes: a segment holding a partial message, a segment holding several messages, and a segment starting mid-message | All three are normal on TCP; the documentation lists them explicitly, including cut-off (snap-length) packets where `len` and `reported_len` of the Tvb differ |
| Loop inside the dissector to dissect multiple messages in one buffer | Wireshark calls the dissector once per segment, not once per message |
| Validate length and checksum fields and add expert information when they fail | Relation validation is what turns a pretty printer into a verification tool |
| Keep field names stable once published | Filters, scripts, and reports written against the dissector break when names change |

### Scapy

Scapy (documented Python packet framework) builds and dissects packets as
stacked layers:

| Element | Behaviour |
|---|---|
| `Packet` subclass with `fields_desc` | Defines a new layer as an ordered list of field objects; the same definition dissects received bytes and builds outgoing bytes |
| Field classes | Typed fields for bits, bytes, short and long integers in both byte orders, length and count fields that can be bound to another field, conditional fields, and string and payload fields |
| `bind_layers` | Binds a layer to follow another layer based on a field value (for example a TCP port or a type field), which is how a custom stack is assembled |
| `rdpcap`, `wrpcap` | Read and write capture files |
| `sniff` | Captures live traffic where permitted |
| Dissection defaults | Unknown payload remains a `Raw` layer, which is the scripting equivalent of Wireshark's opaque `Data` |

Use Scapy when the decoder must also construct messages (lab replay or a test
client within scope), when analysis is a Python pipeline, or when a quick
layer definition is faster than a Lua dissector. A Scapy layer definition and
a layout table should be kept in one-to-one correspondence.

### Kaitai Struct

Kaitai Struct is a declarative binary-format description language:

| Element | Behaviour |
|---|---|
| `.ksy` file | YAML specification with `meta` (identifier, default endianness, encoding), `seq` (ordered fields), `types` (nested structures), `enums`, and `instances` (lazily parsed values at computed positions) |
| Field attributes | `id`, `type` (for example `u1`, `u2`, `u4`, `s4`, `f8`, `str`), `size`, `contents` for fixed magic values, `repeat` with `repeat-expr` or end-of-stream forms, `if` for conditional fields, and `valid` for value constraints |
| `switch-on` | Selects a type based on a previously parsed field, which models type-dispatched bodies directly |
| `process` | Applies documented transformations such as XOR or zlib decompression to a field before parsing it |
| Compiler (`ksc`) | Generates parsers for many target languages (including Python, Java, JavaScript, C++, Go, Rust) from one specification, plus graph documentation |
| Format gallery | A public collection of existing `.ksy` specifications (including network formats such as DNS, IPv4, IPv6, TCP, UDP, WebSocket, pcap, and serialization formats such as Protobuf and MessagePack) that serve as worked examples of the language |

Use a `.ksy` when the specification itself is the deliverable: it is precise,
machine-checkable, and generates a working parser, which makes it a strong
verification that a layout table is complete and self-consistent.

### Structured editors and templates

| Tool class | Examples | Role |
|---|---|---|
| Hex editors with structure templates | ImHex (pattern language), 010 Editor (binary templates), Hex Fiend (Tcl templates) | Interactive layout prototyping against a hex view before committing to a dissector |
| Binary analysis utilities | `xxd`, `hexdump`, `od` in the terminal; Python `bytes` slicing in scripts | Ground-truth byte inspection; every claim traces back to bytes these tools show |
| Construct (Python library) | Declarative binary parsing library | An alternative to Kaitai or Scapy for a Python-only decoder with adapters and computed fields |
| GNU poke | Interactive editor for structured binary data with its own language | Exploratory probing of a format with a REPL-like workflow |

### Protobuf and gRPC tooling

| Tool | Documented behaviour | Limits that matter |
|---|---|---|
| `protoc --decode_raw` | Reads an arbitrary Protobuf message from standard input and prints field numbers, wire types, and values as text; no `.proto` files are given with this flag | Decodes but does not re-encode modified messages; nested messages appear as bytes until decoded recursively |
| `protoc --decode=<type>` and `--encode=<type>` | Decodes or encodes using a message type from supplied `.proto` files | Requires a schema; this is the validation step for a reconstructed schema |
| `protoc --descriptor_set_out` / `--descriptor_set_in` | Writes or reads a FileDescriptorSet (a serialized descriptor.proto message) | The set is itself a Protobuf message and can be inspected with the same tools |
| blackboxprotobuf (NCC Group, MIT) | Python library (`decode_message` returns a message dictionary plus a generated type definition; `encode_message` re-encodes using a type definition), plus a command-line tool and integrations for Burp Suite (Jython extension) and mitmproxy; type definitions can be imported from and exported to `.proto` form | Types are best-effort guesses from wire types and content and often need analyst correction; field names are not recovered; its `.proto` import and export use a partial parser that does not resolve imports (per its documentation as catalogued by AwesomeREA) |
| protobuf-inspector | Heuristic pretty-printer for schema-less Protobuf blobs; tries each length-delimited field as a nested message, then as a packed array, then as a string, then as a hex dump | Heuristic order means a field can be displayed with the wrong interpretation; use it for triage, not proof |
| protodump | Scans a binary for serialized FileDescriptorProto records (located via embedded `.proto` file names) and writes recovered `.proto` files | Only works when a binary actually embeds descriptors |
| pbtk (Protobuf Toolkit) | Extracts Protobuf definitions from compiled binaries and can interact with services for definition recovery | Same dependency on embedded artefacts |
| prototools (ThalesGroup, MIT) | Suite including a lossless binary-to-text converter and an interactive viewer for Protobuf inspection, presented at GreHack 2026 | Newer tooling; corroborate behaviour against `protoc` output |
| protoscope (Protocol Buffers project) | A simple language for describing and dumping the low-level wire format | Describes wire snippets; it is not a schema recovery tool |
| grpcurl | Command-line gRPC client; `list` and `describe` use server reflection when available, or supplied `.proto` files or protosets (`-import-path`, `-proto`, `-protoset` options); can emit a protoset of a reflected service | Reflection must be enabled for the reflection route; otherwise a schema source is required |
| grpcui | Web UI counterpart to grpcurl for interactive calls | Same schema requirements as grpcurl |
| Wireshark gRPC and Protobuf dissectors | Dissect HTTP/2-carried gRPC; the Protobuf dissector can use `.proto` search paths and a mapping from message names to dissect payloads | Without a schema, payloads decode generically; HPACK state requires the connection start (see Techniques) |
| mitmproxy with a Protobuf or gRPC content view or addon | Proxies HTTP, HTTP/2, and WebSocket traffic and can decode Protobuf payloads when a schema or a black-box addon is supplied | A proxy is an active position; use only within scope and with TLS interception authorized |

### Protocol inference and modelling tooling

| Tool | Documented behaviour | Role |
|---|---|---|
| Netzob | Python framework for protocol inference: imports traces, clusters messages, infers fields with alignment (Needleman-Wunsch), static and delimiter splitting, finds relations between fields (size and checksum relations are named features), models symbols and a state grammar, and can generate or fuzz from the model | Semi-automated vocabulary and grammar inference for custom protocols |
| LearnLib | Java library for active automata learning implementing L* and variants, the TTT algorithm, and others, with membership and equivalence oracles and conformance-testing strategies (random words, random walk, W-method family) | Active Mealy-machine learning against a resettable lab system |
| AALpy | Python library for active and passive automata learning (deterministic, nondeterministic, stochastic, and pushdown models) | Scripted learning where a Python harness is preferred |
| StateLearner and related TLS learning setups | Published research harnesses built on LearnLib that learned state machines of TLS and other implementations | Evidence that active learning works on real protocol implementations, and a source of practical lessons (reset, alphabet design, timeouts) |
| boofuzz | Python generation-based network fuzzer, fork and successor of Sulley: messages are built from primitives and blocks, size and checksum fields can be computed automatically, sessions connect requests into a state graph, and monitors detect and record failures | Robustness testing of a lab endpoint once a model exists; active technique, scope-gated |

### Zeek for protocol logging at scale

Zeek is a passive network security monitor whose protocol analyzers turn
traffic into structured logs. In reconstruction work it serves two purposes:

| Use | Detail |
|---|---|
| Baseline of the known | Running Zeek over a capture (`zeek -r capture.pcap`) produces `conn.log` (every TCP, UDP, and ICMP connection with duration, byte counts, and connection state), plus protocol logs such as `dns.log`, `http.log`, and `ssl.log`, and `weird.log` for protocol anomalies |
| Anomaly contrast | Traffic Zeek cannot attribute to a known protocol, or that generates `weird.log` entries, is a prioritized candidate list for custom-protocol work |
| Custom analyzers and scripts | Zeek's scripting language and its analyzer framework (including the Spicy parser generator in current Zeek) allow a reconstructed protocol to be implemented as an analyzer that emits structured logs |

Zeek is corroboration, not a substitute for dissection: its logs summarize
what its analyzers understood, and an empty log is evidence that no loaded
analyzer claimed the traffic, not that the traffic is unimportant.

### Entropy, compression, and binary utilities

| Tool | Documented behaviour | Use |
|---|---|---|
| binwalk | Scans binary data for known signatures; its entropy mode (`-E`) computes Shannon entropy over blocks and graphs it | Screening firmware blobs and large payloads for compressed or encrypted regions |
| `ent` | Reports entropy, chi-square statistics, arithmetic mean, and serial correlation for a byte stream | A second entropy opinion on a carved region |
| Python standard tooling | `zlib`, `gzip`, `lzma`, `bz2`, `struct`, `binascii.crc32`, and hashlib in scripts | Compression trials, field unpacking, and checksum experiments without new dependencies |
| CRC catalogue tooling and scripts | Named CRC parameter sets (for example the RevEng CRC Catalogue) implemented as a brute-force harness | Phase 4 checksum identification |
| `file` | Identifies data by magic numbers | A first guess only; a custom protocol usually returns `data`, which is itself informative |

### Client-side and endpoint tooling

| Tool or artefact | What it gives the reconstruction | Conditions |
|---|---|---|
| REA or a native reverse-engineering platform applied to the client binary | Serializer and parser functions, dispatch tables, string references, embedded descriptors | Binary analysis is a separate discipline; this skill consumes its outputs (function locations, recovered constants, descriptor blobs) |
| friTap | Frida-based tool that hooks TLS library functions (OpenSSL, BoringSSL, NSS, GnuTLS and others) in a running process and produces key logs and plaintext PCAPs | Requires the ability to instrument an owned or in-scope client; coverage varies by platform and TLS library |
| SSLKEYLOGFILE-producing clients | Browsers and curl write NSS-format key logs when the environment variable is set before the process starts | The capture and the key log must be from the same sessions; the variable must be set before the client starts |
| Application logs and debug builds | Log lines often name message types and field values in the developer's own terms | Logs are claims by the implementation; corroborate against wire bytes |
| Test suites and example traffic in a repository | Known-good message examples with expected decodes | Treat as high-value ground truth for decoder tests |

### Repository and knowledge indexes used as maps

Public repositories are learning indexes, not sources of copyable text and
never runtime dependencies:

| Index class | Standout examples consulted | How they were used |
|---|---|---|
| Awesome lists for reverse engineering | morluto/awesome-reverse-engineering; reacher-z/Awesome-REA (737 protocol entries at the time consulted) and its AwesomeREA catalogue site | Maps to protocol tools (Netzob, Scapy, boofuzz, blackboxprotobuf, protodump, pbtk, protobuf-inspector, friTap) that were then verified in their own documentation |
| Binary-parsing awesome list | dloss/awesome-binary-parsing (maintained as binary-parsing) | Map to Kaitai Struct, Construct, RecordFlux, ImHex, and related format-description tooling |
| Kaitai format gallery | kaitai-io/kaitai_struct_formats (CC0-1.0 specifications) | Worked `.ksy` examples for network and serialization formats |
| Practitioner knowledge bases | HackTricks (HackTricks-wiki/hacktricks) and PayloadsAllTheThings (swisskyrepo/PayloadsAllTheThings) | Orientation on service and protocol enumeration habits; no payload content is needed for this skill and none was carried over |
| Tool repositories | nccgroup/blackboxprotobuf (MIT), ThalesGroup/prototools (MIT), kaitai-io/kaitai_struct_compiler, wireshark/wireshark | Primary documentation for tool behaviour and limits |

## Evidence & reporting

### Evidence -> Finding -> Path structure

Every reported item follows this chain, with no step skipped:

| Step | Content | Test it must pass |
|---|---|---|
| Evidence | The raw artefact reference: capture file hash, frame numbers, byte offsets, hex excerpt, tool and version, and the exact command or dissector version used | Another analyst with the artefact can locate the same bytes |
| Finding | The claim the evidence supports, stated with its confidence label (Observed, Corroborated, Inferred, Unknown) and its scope (which message types, sessions, and directions it covers) | The claim does not exceed the evidence: sample size and coverage are stated |
| Path | The reasoning and procedure from evidence to finding: the hypothesis, the tests run, the alternatives rejected and why, and the reproduction steps | Re-running the path on the stated evidence produces the finding; running it on held-out evidence is reported separately |

A finding without a path is an opinion. Evidence without a finding is a data
dump. Both are incomplete reporting.

### Evidence handling rules

| Rule | Detail |
|---|---|
| Preserve originals | Original captures and binaries are hashed on receipt and never modified; all work happens on copies |
| Cite frame numbers, not screenshots alone | A screenshot may illustrate, but the citation is file plus frame number plus byte offset |
| Record tool versions | Dissector behaviour and field names change between Wireshark versions; record versions for every tool in the evidence index |
| Record negative results | A decompression trial that failed, a CRC family that matched nothing, and a reflection query that was refused are evidence and belong in the report |
| Separate observation from interpretation in notes | Keep a raw observation log distinct from the layout tables so later reinterpretation does not rewrite history |
| Redact by default in excerpts | Credentials, session tokens, personal data, and unrelated third-party traffic are redacted in reports; the redaction is marked, and the unredacted artefact stays under the data-handling record from the authorization gate |
| Time discipline | Record the capture clock source and time zone; correlate timestamps only within a stated tolerance |

### Minimum report contents

| Section | Contents |
|---|---|
| Scope and authorization summary | The gate record, summarized; methods actually used versus methods permitted |
| Artefact index | Every capture and binary with hash, source, capture conditions, and known gaps |
| Transport and session summary | Conversations, directions, session boundaries, retransmission and truncation notes |
| Message catalogue | One row per message type: name or provisional label, direction, type value, typical length, frequency, example frames, confidence |
| Layout tables | One table per message type: offset, size, field name, encoding, valid values, relations, evidence frames, confidence |
| Framing rule | The executable rule plus its whole-stream test result |
| Relations | Every length, count, offset, and checksum relation with full parameters and the sample set it was proven on |
| State diagram | Diagram plus a transition table; unobserved transitions listed |
| Serialization findings | Recovered `.proto` or `.ksy` artefacts, reflection or descriptor provenance where used, and round-trip results |
| Encryption assessment | Opaque regions, entropy method and window, routes to plaintext that exist or do not, and the resulting limits on findings |
| Decoder | Where the dissector or script lives in the deliverable, its version, its test coverage, and its known parse failures |
| Open questions | Unresolved fields, untested message types, ambiguities that wire data cannot resolve, each with what would resolve it |
| Reproduction appendix | Exact commands and steps to regenerate every table and figure from the artefacts |

### Worked example format (one per common message type)

| Part | Example shape |
|---|---|
| Raw evidence | File, frame numbers, direction, and a hex excerpt with offsets marked |
| Decode table | Each field with its bytes, decoded value, and interpretation |
| Relations check | Length field predicts the frame end: yes or no with numbers; checksum recomputes: algorithm, covered range, result |
| Confidence | Which parts are Corroborated and which remain Inferred, and why |

### Severity and impact language for protocol findings

Protocol reconstruction findings are usually descriptive, not vulnerabilities.
When a reconstruction does reveal a security-relevant property, state it
precisely:

| Property | Precise statement form |
|---|---|
| No authentication on a message type | Name the message type, the evidence (a lab replay or a code path), and the scope in which it was tested |
| No integrity beyond a CRC | State that the integrity value is an unkeyed error-detection code (name it) and therefore does not authenticate a sender; do not call a CRC a security control |
| Cleartext sensitive field | Name the field, its offset, and an example frame with the value redacted |
| Reflection or introspection exposed | Name the service, the query that succeeded, and the authorization context in which it was tested |
| Parser discrepancy | Name the two parsers, the exact bytes, and the differing interpretations; parser differentials are a classic source of smuggling and filter-bypass issues in HTTP and are worth testing wherever two parsers consume one protocol |

## Defence notes

Defensive content is written for the owner of a protocol or a network: how to
make a protocol easier to specify and monitor, and how to detect abuse of the
properties discovered during reconstruction.

### Designing protocols that do not need reverse engineering

| Practice | Benefit |
|---|---|
| Publish a specification and a schema (`.proto`, `.ksy`, ASN.1 module) with versioning rules | Removes ambiguity for implementers, operators, and incident responders |
| Include an explicit version field and a defined unknown-field and unknown-type policy | Prevents the version-skew parsing failures that reconstruction so often uncovers |
| Use a standard serialization and standard framing where possible | Existing dissectors, validators, and monitors work immediately |
| Authenticate messages with a real MAC or AEAD; never present a CRC as integrity protection | A CRC detects line noise, not an adversary; Modbus is the standing example of a widely deployed protocol with no authentication, where the function code alone separates a read from a control write |
| Encrypt with TLS 1.3 or an equivalent modern construction, with forward secrecy | Protects content; accept that metadata (endpoints, timing, sizes) remains visible and design with that in mind |
| Validate every length, count, and offset before use in every parser | The recurring dissector CVE pattern (CVE-2023-0666 in Wireshark's RTPS dissector, CWE-122 and CWE-787; CVE-2017-13766 in the Profinet I/O dissector) is a trusted length field; the same bug class in a production parser is usually more serious |
| Fuzz every parser with a model-based fuzzer (boofuzz or equivalent) and with malformed captures before release | Parser crashes found in the lab are cheaper than parser crashes found by others |
| Log message types and state transitions with identifiers that match the specification | Makes monitoring and incident reconstruction possible without reverse engineering |

### Detection and monitoring opportunities

| Signal | Where it is seen | What it can indicate |
|---|---|---|
| Known protocol on an unusual port, or an unknown protocol on a known port | Zeek `conn.log` service field, Wireshark Decode As results | Misconfiguration, tunnelling, or an undocumented service |
| Protocol anomalies from a mature analyzer | Zeek `weird.log`, Suricata decoder events | Malformed traffic, parser evasion attempts, or a failing implementation |
| A new message type value in an established custom protocol | Custom dissector statistics over time | A firmware or software update, a test build in production, or unauthorized tooling |
| Checksum or length validation failures at a monitor | Dissector expert information aggregated over time | Transmission problems, a desynchronized tap, or crafted traffic |
| gRPC reflection succeeding from an external address | Server logs, proxy logs | An introspection surface exposed beyond its intended audience |
| Heartbeat or beacon interval changes | Timing analysis of periodic message types | A configuration change, a different client build, or a second implementation |
| Two parsers disagreeing on one message | Differential testing between a monitor's dissector and the endpoint's parser | A smuggling or filter-bypass condition in protocols where a gateway and a backend both parse (the HTTP request smuggling class is the best documented example) |

### Hardening existing deployments

| Action | Notes |
|---|---|
| Disable gRPC server reflection in production, or restrict it by network and authentication | Reflection is a development convenience; several security guides treat its production exposure as a finding in itself |
| Disable unneeded Wireshark dissectors when analysing untrusted captures in bulk | Use `--disable-protocol` or the enabled-protocols dialog; keep the installation patched |
| Put unauthenticated legacy protocols (Modbus, and similar) behind network segmentation and a protocol-aware gateway that can restrict function codes | Where replacement is impossible, restricting write function codes (Modbus 0x05, 0x06, 0x0F, 0x10) to named sources is a concrete, monitorable control |
| Treat key log files as secrets | Anyone holding a capture plus its key log can read the traffic; store, transmit, and delete key logs under the same rules as credentials |
| Prefer pcapng-embedded secrets over loose key log files where the workflow supports it | Keeps the secret bound to the one capture it decrypts |

## Common mistakes

| Mistake | Why it fails | Correct practice |
|---|---|---|
| Equating packets with messages | TCP is a stream (RFC 9293); segmentation is arbitrary and retransmission duplicates bytes | Reassemble first; find framing inside the payload |
| Analysing one session only | Counters, identifiers, and negotiation options vary across sessions and clients | Require multiple sessions, ideally from different clients and times |
| Declaring a field from one sample | A coincidence in one message becomes a false layout | Require the relation to hold across the sample set and on held-out data |
| Ignoring byte order until late | Every multi-byte interpretation is wrong in the meantime | Test both orders for every numeric candidate at first contact |
| Assuming a length includes the header | Off-by-header errors masquerade as a payload field at the end of every message | Test all inclusion variants and record the constant |
| Calling every trailing value a CRC32 | Trailing values are also MACs, timestamps, counters, and padding | Brute-force named families over stated ranges; report a non-match as a result |
| Stopping checksum search at one algorithm | CRC parameter space is wide; the first family tried is often wrong | Search named parameter sets systematically and record parameters, not just a family name |
| Treating entropy as proof of encryption | Compression is equally high entropy (binwalk's own documentation makes this point) | Run compression trials and look for cryptographic framing before concluding |
| Claiming a cipher or mode from block-size multiples | Padding, framing, and aggregation also produce multiples | Report the observation and the alternatives; identify cryptography by its framing and handshake, not by length arithmetic |
| Trying to decrypt TLS 1.3 with a server RSA key | TLS 1.3 mandates forward secrecy (RFC 8446); the method cannot work | Use a key log from an endpoint, a controlled termination point, or endpoint telemetry |
| Decoding Protobuf LEN fields as strings by default | Bytes and nested messages are also LEN; invalid UTF-8 and coincidental parses mislead | Test string, nested, packed, and bytes readings across many samples |
| Assuming Protobuf field names can be recovered from the wire | Names are never transmitted; only numbers and wire types are | Recover names from descriptors, reflection, code, or controlled variation, or leave provisional labels |
| Stripping gRPC DATA frames without removing the 5-byte prefix | The first bytes decode as a spurious field and the rest desynchronizes | Remove the compressed flag plus 4-byte length per message, then decode |
| Ignoring the compressed flag in gRPC framing | A compressed message fed to a Protobuf decoder produces garbage that looks like a new format | Check the flag; decompress (commonly gzip) before decoding |
| Starting HPACK or state analysis from a mid-connection capture | Dynamic table and flow-control state are missing | Record the gap; prefer captures from the connection start for gRPC work |
| Writing a dissector that assumes one message per segment | It desynchronizes on the first coalesced or split message | Implement the desegmentation contract and a multi-message loop |
| Letting a dissector throw errors on truncated packets | Snap-length captures and mid-stream starts become unusable | Length-check every read; degrade gracefully and mark the packet |
| Treating a failed reflection query as proof a service is not gRPC | Reflection is optional and often disabled | Use `:path`, content type, and framing evidence from captures |
| Treating an empty Zeek log or a missing Wireshark dissector as proof of absence | Both mean only that no analyzer claimed the traffic | State the result as unclassified traffic and analyse the payload directly |
| Mixing captures with different capture filters or snap lengths without noting it | Apparent protocol differences are capture artefacts | Record capture conditions per artefact in the evidence index |
| Replaying a message before understanding its semantics | A replayed write, command, or actuation can have real effects | Assess semantics first; replay only within explicit active permission |
| Reporting Inferred fields with the same confidence as proven ones | Downstream users build on sand | Carry confidence labels into the specification and the decoder comments |
| Copying a layout from a similar-looking protocol | Vendors reuse shapes with different details; resemblance is not evidence | Treat similarity as a hypothesis generator and prove every field locally |
| Forgetting reserved and padding bytes | Unassigned bytes get absorbed into neighbouring fields and corrupt offsets | Give every byte a row in the layout table, including rows named reserved or padding with their observed values |

## Self-check

- [ ] Authorization gate is recorded: target, scope, permission, permitted and prohibited methods, data handling, and stop conditions.
- [ ] Every artefact is hashed, sourced, and listed with its capture conditions and known gaps.
- [ ] Packets and messages are distinguished throughout; stream reassembly was performed where the transport required it.
- [ ] A framing rule is stated in executable form and was tested against a complete flow with no unexplained leftover bytes.
- [ ] Every byte of the common message types appears in a layout table, including bytes marked unknown, reserved, or padding.
- [ ] Endianness and integer encoding were tested for every multi-byte numeric field, in both orders where applicable.
- [ ] Every length, count, and offset field is proven as a relation across the sample set, or listed as unresolved.
- [ ] Every checksum claim states the algorithm, all parameters, the covered range, and the stored byte order, and matched every sample.
- [ ] A value that no unkeyed algorithm reproduces is reported as a possible keyed integrity value, not as a failed CRC search.
- [ ] Message types are catalogued with direction, frequency, example frames, and confidence labels.
- [ ] Semantics claims rest on controlled variation, code evidence, or a second capture - not on resemblance alone.
- [ ] The state diagram accounts for every observed session, and unobserved transitions are marked as unobserved.
- [ ] Serialization identification used structural tests, and compression trials preceded any encryption conclusion.
- [ ] For Protobuf work: field numbers and wire types are tabulated, LEN ambiguities were tested three ways, and the candidate schema round-trips canonical samples or its differences are documented.
- [ ] For gRPC work: the 5-byte prefix and compressed flag were handled, method paths were taken from `:path`, call types from message counts, and the schema route used (reflection, descriptor, or inference) is stated.
- [ ] Encryption limits are stated honestly: no guessed plaintext, cipher, or key is reported as a finding, and the lawful route to plaintext (or its absence) is recorded.
- [ ] The decoder or dissector handles partial messages, multiple messages per segment, and truncated packets, and was tested on held-out captures with failures reported.
- [ ] Evidence, finding, and path are present for every reported item, with frame-level citations and tool versions.
- [ ] Negative results (failed trials, refused queries, unmatched algorithms) are recorded in the report.
- [ ] Sensitive data in excerpts is redacted, key logs are handled as secrets, and no out-of-scope system was contacted.
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references

Standards and official specifications (primary sources, highest credibility):

- RFC 768 - User Datagram Protocol (UDP).
- RFC 791 - Internet Protocol (IPv4 header, header length in 32-bit words, header checksum).
- RFC 792 - Internet Control Message Protocol (ICMP).
- RFC 826 - Address Resolution Protocol (ARP).
- RFC 1035 - Domain Names: Implementation and Specification (DNS message format, header counts, name compression).
- RFC 1071 - Computing the Internet Checksum.
- RFC 1950, RFC 1951, RFC 1952 - zlib, DEFLATE, and gzip formats.
- RFC 2104 - HMAC: Keyed-Hashing for Message Authentication.
- RFC 6455 - The WebSocket Protocol (frame format, masking, control frames).
- RFC 7541 - HPACK: Header Compression for HTTP/2.
- RFC 8446 - The Transport Layer Security (TLS) Protocol Version 1.3 (mandatory forward secrecy, encrypted handshake).
- RFC 8949 - Concise Binary Object Representation (CBOR).
- RFC 9000 - QUIC: A UDP-Based Multiplexed and Secure Transport (variable-length integers in Section 16, transport parameters in Section 18).
- RFC 9001 - Using TLS to Secure QUIC (Initial packet protection from connection ID and salt).
- RFC 9113 - HTTP/2 (9-byte frame header, frame types, stream states; obsoletes RFC 7540).
- RFC 9260 - Stream Control Transmission Protocol (SCTP; CRC-32c checksum).
- RFC 9293 - Transmission Control Protocol (TCP; stream semantics, sequence and acknowledgement model; obsoletes RFC 793).
- OASIS MQTT Version 5.0 specification, and MQTT 3.1.1 (ISO/IEC 20922) - packet structure, Remaining Length Variable Byte Integer, packet types, CONNECT variable header, Properties.
- Modbus Organization - MODBUS Application Protocol Specification V1.1b3 (MBAP header, function codes, exception responses, CRC-16 in the serial form, LRC in ASCII mode).
- Protocol Buffers encoding documentation (developers.google.com and protobuf.dev) - wire types, tag encoding, varints, ZigZag, packed repeated fields.
- gRPC over HTTP/2 protocol specification (grpc/grpc repository, PROTOCOL-HTTP2.md) - 5-byte message prefix, trailers, call types, grpc-timeout encoding.
- Wireshark Developer's Guide - Lua API chapter (Proto, ProtoField, Dissector, DissectorTable, Tvb, Pinfo, desegmentation) and the Lua dissectors wiki guidance on TCP reassembly cases.
- Wireshark manual pages and User's Guide - tshark options (`-r`, `-Y`, `-R`, `-2`, `-T`, `-e`, `-E`, `-z`, `-d`, `-o`, `--export-objects`, `--disable-protocol`, `-G`).
- Wireshark TLS wiki - key log file format and use, (pre)-master-secret log preference, RSA key limits, pcapng-embedded secrets.

Tool documentation (primary for tool behaviour):

- NCC Group - blackboxprotobuf documentation and repository (MIT) - decode and encode without a schema, type definitions, Burp Suite and mitmproxy integrations, partial `.proto` import and export.
- Kaitai Struct documentation and format gallery (specifications CC0-1.0) - `.ksy` language (`meta`, `seq`, `types`, `enums`, `instances`, `switch-on`, `process`), compiler targets.
- Scapy documentation - building and dissecting layers, `fields_desc`, `bind_layers`, capture file functions.
- Netzob documentation and project papers - vocabulary inference (alignment, static and delimiter splitting, relation and correlation finders, entropy measurement) and grammar inference.
- LearnLib documentation - active automata learning algorithms (L*, TTT) and equivalence-testing strategies.
- AALpy documentation - active and passive learning of Mealy, Moore, and stochastic models.
- boofuzz documentation - generation-based fuzzing, primitives and blocks, computed size and checksum fields, session graphs, monitors.
- Zeek documentation - protocol analyzers, `conn.log` and companion logs, `weird.log`, scripting, and the Spicy parser generator.
- grpcurl documentation - reflection-based `list` and `describe`, protoset output, proto file and import path options.
- binwalk documentation - signature scanning and entropy analysis (`-E`), including the note that compressed and encrypted data are both high entropy.
- friTap documentation - Frida-based TLS key and plaintext extraction from instrumented processes.

Practitioner, conference, and research sources (used as indexes and corroboration, ranked below primary specifications):

- AwesomeREA catalogue and reacher-z/Awesome-REA; morluto/awesome-reverse-engineering - curated, source-reviewed indexes to protocol tools and case studies (Netzob, Scapy, boofuzz, blackboxprotobuf, protodump, pbtk, protobuf-inspector, friTap, Wireshark).
- dloss/awesome-binary-parsing - index to binary format description and parsing tooling (Kaitai Struct, Construct, RecordFlux, ImHex).
- GreHack 2026 - Cracking protobufs: schema recovery, type inference, anomaly detection (ThalesGroup prototools, MIT) - practitioner comparison of `protoc --decode_raw`, protoscope, protodump, pbtk, blackboxprotobuf, protobuf-inspector, and the Wireshark Protobuf dissector.
- Bossert and Guihery and the Netzob project papers - protocol inference terminology (vocabulary, encoding, grammar) and the semi-automated inference process.
- Vaandrager and collaborators; LearnLib case-study literature - active learning of real protocol implementations (TLS, TCP, BLE, NFC, UDS), including lessons on alphabets, resets, and timers; Mealy machines with one timer as a research extension.
- Lyda and Hamrock - Using Entropy Analysis to Find Encrypted and Packed Malware (IEEE Security and Privacy, 2007) - entropy as a screening signal and its limits.
- HackTricks (HackTricks-wiki) and PayloadsAllTheThings (swisskyrepo) - practitioner knowledge bases consulted for enumeration context only.

Vulnerability records (each cross-checked against its CVE and NVD record and the corresponding Wireshark security advisory):

- CVE-2023-0666 - heap-based buffer overflow (CWE-122, CWE-787) in the Wireshark RTPS dissector; fixed in 4.0.6; Wireshark advisory wnpa-sec-2023-18.
- CVE-2017-13766 - out-of-bounds write in the Wireshark Profinet I/O dissector; fixed in 2.2.9 and 2.4.1.
- The wider Wireshark dissector advisory history (wnpa-sec series) - the recurring pattern of insufficient validation of wire-supplied length and field values in parsers.

Contradictions and resolutions applied while writing:

- TLS decryption with a server private key: older guidance presents it as a general method; the Wireshark TLS wiki and RFC 8446 together limit it to non-ephemeral RSA key exchange in TLS 1.2 and earlier, and it cannot work for TLS 1.3. This skill follows the narrower, current statement.
- Entropy as an encryption test: some practitioner material treats near-maximal entropy as proof of encryption; binwalk documentation and the entropy literature state that compression produces the same signal. This skill treats entropy as screening only and requires compression trials and framing evidence.
- Protobuf group wire types: some summaries list four wire types and omit groups, others list six. The encoding specification defines six values with 3 and 4 as deprecated group delimiters; this skill lists all six with that status.
- HTTP/2 PRIORITY: RFC 9113 retains the frame type while deprecating the priority signalling semantics (further addressed by RFC 9218); this skill records the frame type with that caveat rather than omitting it.

### Verified primary sources (annotated)

> [!NOTE]
> Each entry below was checked against the publisher's own page or repository. Use the exact title and URL when citing; a homepage alone is not evidence for a specific claim.

| Source (exact title) | URL | What it proves in this skill |
|---|---|---|
| RFC 6455: The WebSocket Protocol | https://www.rfc-editor.org/rfc/rfc6455 | Frame format, masking and control frames |
| RFC 8446: The Transport Layer Security (TLS) Protocol Version 1.3 | https://www.rfc-editor.org/rfc/rfc8446 | Encrypted handshake/forward secrecy limits on passive decryption |
| RFC 9000: QUIC: A UDP-Based Multiplexed and Secure Transport | https://www.rfc-editor.org/rfc/rfc9000 | Variable-length integers (§16) and transport parameters (§18) |
| RFC 9113: HTTP/2 | https://www.rfc-editor.org/rfc/rfc9113 | 9-byte frame header, frame types and stream states |
| RFC 9293: Transmission Control Protocol (TCP) | https://www.rfc-editor.org/rfc/rfc9293 | Stream semantics, sequence/acknowledgement model |
| tshark(1) — Wireshark manual page | https://www.wireshark.org/docs/man-pages/tshark.html | -r/-Y/-T/-e/-z/-d options and Lua script loading |
| Wireshark Developer's Guide: Part II. Wireshark Development | https://www.wireshark.org/docs/wsdg_html_chunked/PartDevelopment.html | Lua API (Proto/ProtoField/DissectorTable) and dissector structure |
| Protocol Buffers: Encoding | https://protobuf.dev/programming-guides/encoding/ | Wire types, tag encoding, varints and ZigZag |
| MQTT Version 5.0 — OASIS Standard | https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html | Packet structure and Remaining Length variable byte integer |
| Scapy documentation | https://scapy.readthedocs.io/en/latest/ | Layer building/dissection, fields_desc and bind_layers |

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

protocol-reverse - infer framing from a captured stream.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/protocol_reverse.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py protocol-reverse --help
```

Sinopsis: `usage: protocol_reverse [-h] [--max-left MAX_LEFT] [--evidence EVIDENCE] capture`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py protocol-reverse <capture>
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py protocol-reverse --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--max-left MAX_LEFT` | — |
| `--evidence EVIDENCE` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
