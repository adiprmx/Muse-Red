# Reading Logs and Packets: The Field's Two Raw Materials

*You are here: Library (trunk) — back to the [Library front door](README.md)*
**Level:** <kbd>Start here</kbd> — written for a reader with no security background at all.

```mermaid
flowchart LR
    A["Library"]
    B["Trunk: the opening chapters"]
    C["Chapter 05: Reading Logs and Packets"]
    A --> B
    B --> C
```

Almost everything a security practitioner ever *knows* — as opposed to suspects, guesses, or repeats from a headline — arrives through two raw materials. The first is the **log**: the diary that machines write about themselves, line by line, as events happen. The second is the **packet**: the actual traffic on the wire, captured and read back, parcel by parcel. Alerts, dashboards, timelines, incident reports, courtroom exhibits — all of them are cooked dishes. Logs and packets are the ingredients, and this chapter teaches you to read the ingredients raw.

That skill is more foundational than it sounds. Every later branch of this Library assumes you can open a log file and follow it, and can look at a packet capture and say what actually crossed the wire. Tools will change across your career; vendors will rename everything twice. The two raw materials do not change. A log line written in 2005 and a log line written this morning obey the same anatomy, and a packet captured today is built from the same parts as the packets chapter 02 described. Learn to read these two things slowly and honestly, and the rest of the field becomes a matter of vocabulary.

**Before you start:** Chapter 01, [How the Web Works](01-foundations-how-the-web-works.md), for the requests and responses that web logs record; chapter 02, [Networks, Systems, and Identity](02-foundations-networks-systems-and-identity.md), for packets, ports, and the machine diary it introduced; and chapter 03, [How Security Work Is Framed](03-foundations-how-security-work-is-framed.md), for the permission frame that the gate below applies. Nothing else is assumed. Every command in this chapter is shown so you can read it; running any of them belongs on machines and networks you own or are authorised to work on.

> [!CAUTION]
> **The gate:** Capturing traffic or reading other people's logs is only lawful and ethical where you are authorised — your own machines, your own network, or a written mandate that names the systems, the data, and the time window, exactly as chapter 03 framed it. A packet capture can contain other people's passwords, messages, and private lives; a log file is a diary of what real people did and when. Skill does not create permission. If you do not have authorisation for a system, its logs and its traffic are not yours to read, however easy they are to reach — and everything this chapter teaches is written for the authorised side of that line.

**The full reference:** This chapter is the plain-language foundation. The operator-level treatment of the same ground lives in two skills: [`Arsenal/security-operations/siem-log-analysis/SKILL.md`](../Arsenal/security-operations/siem-log-analysis/SKILL.md), which works logs at scale inside a SIEM — query languages, log-source fluency, and hunting discipline — and [`Arsenal/security-operations/network-security-monitoring/SKILL.md`](../Arsenal/security-operations/network-security-monitoring/SKILL.md), which works the network side — sensor placement, Zeek and Suricata records, and packet work as the last resort. Where this chapter and those skills use the same words, they mean the same things; where a skill adds precision, the skill wins.

> [!NOTE]
> **At a glance:**
> A <mark>log</mark> is a machine's diary: one timestamped line per event, written by the program it happened to.
> Every log line has an anatomy — when, from what, how serious, and what happened — whether it is written as old-style syslog text or as structured JSON fields.
> A <mark>packet</mark> is one labelled parcel of traffic; a capture is those parcels kept, so the wire can be re-read after the fact.
> The tools are few and durable: `grep` and `jq` for logs, `tcpdump` for capturing, Wireshark and `tshark` for reading captures.
> Time is the eternal trap: timestamps from different machines only agree after timezones and clocks are checked — and a missing log line is a scoped fact, never a verdict.

## Two raw materials: the diary and the wire

> **The big idea:** Logs tell you what machines *recorded*; packets tell you what the wire *carried* — and the craft is knowing which witness answers which question.

Chapter 02 introduced logs in one paragraph, as the machine's diary. This chapter promotes that paragraph to a discipline, and pairs it with the diary's counterpart.

A **log** is written *by a participant*. The SSH service on a server decides what a login attempt is worth recording, writes one line about it, and moves on. The web server writes one line per request it handled. The firewall writes one line per connection it judged. Logs are therefore testimony: considered, formatted, and limited by what the witness was built to notice. A program cannot log what it was never taught to see, and it logs in its own dialect, on its own clock.

A **packet capture** is written by an *observer*. A sensor — or your own machine, running a capture tool — copies the parcels crossing a point on the network, exactly as they crossed, without asking any participant to summarise them. Packets are therefore closer to a photograph than to testimony: dumber, heavier, and harder to argue with. The capture does not know what a "login" is. It knows bytes, addresses, ports, and times — and from those, *you* reconstruct the login.

The two witnesses correct each other, and the skills this chapter feeds are built on the correction:

- When a log says a login succeeded and the capture shows no traffic to the authentication service, one of them is lying, broken, or looking at a different machine — and finding out which is the work.
- When an alert claims an attack and the capture shows the pattern matched once, inside otherwise ordinary traffic, the alert's story shrinks to its true size.
- When both witnesses are silent, the honest question is not "did it happen?" but "was anyone positioned to see it?" — the subject of this chapter's last body section.

```mermaid
flowchart LR
    A["An event happens on a machine"]
    B["The program writes a log line"]
    C["Log file on the machine"]
    D["Logs shipped to a central store"]
    E["Analyst queries and reads"]
    A --> B
    B --> C
    C --> D
    D --> E
```

Hold the diary image and one more consequence follows. A diary is written *contemporaneously* — at the time, in order, before anyone knew which entries would matter. That is what makes logs evidence rather than narrative: the entry about Tuesday's failed login was written on Tuesday, by a program with no stake in Thursday's investigation. It is also what makes them fragile in a specific way chapter 02 already flagged: whoever controls the machine can edit the diary afterwards, which is why serious environments ship each line promptly to a separate store the machine's own accounts cannot touch.

> [!IMPORTANT]
> Treat every log you read as testimony from a witness with a known position, a known clock, and known blind spots. The first questions about any log are never about its contents. They are: *which program wrote this, on which machine, watching what, and how did the lines reach me unaltered?*

## What a log is: the anatomy of a log line

> **The big idea:** Every log line, in every dialect ever invented, answers the same four questions — when, from what, how serious, and what happened.

Strip any log line from any system on earth down to its skeleton and the same four bones appear:

1. **When** — a <mark>timestamp</mark>: the date and time the event happened, as the writing machine understood them. Everything in an investigation is ordered by these values, which is why their traps get a section of their own below.
2. **From what** — the <mark>source</mark>: which machine, and usually which program on that machine, is speaking. A line without a trustworthy source is a rumour.
3. **How serious** — the <mark>severity</mark>: the writer's own grading of the event, from routine chatter to emergency. Severity is an opinion recorded at writing time, by the program's author — useful, and never a substitute for your own judgement.
4. **What happened** — the <mark>message</mark>: the event itself, in words or in fields — who logged in, from where, what was requested, what was refused.

Here is one event wearing the oldest common costume, a traditional Linux log line:

```text
Mar  4 09:14:05 web-01 sshd[2210]: Failed password for root from 203.0.113.77 port 40244 ssh2
```

Read it against the anatomy:

- **When:** `Mar  4 09:14:05` — March 4th, at 09:14 and 5 seconds. Note what is *missing*: no year, and no timezone. Hold that thought; it returns.
- **From what:** `web-01` is the machine; `sshd` is the program (the SSH service from chapter 02 — the administration door, port 22); `2210` is that program's process ID, the PID from chapter 02, naming which living instance of the service wrote the line.
- **How serious:** not stated. The traditional format leaves severity to be carried elsewhere (in the syslog machinery below) or to be inferred from the words.
- **What happened:** `Failed password for root from 203.0.113.77 port 40244 ssh2` — a password login attempt for the account `root` — the landlord account from chapter 02 — arrived from the address `203.0.113.77`, and it *failed*. The attempt's own source port (40244) and the protocol detail (`ssh2`) ride along as specifics.

One line, and you already hold the working shape of an investigation: an actor (an address), an action (a password attempt), a target (the landlord account), an outcome (failure), and a moment in time. Professional log reading is this same act, repeated at speed, in dialects that vary — and never in substance.

> [!NOTE]
> The exhibits in this chapter are invented teaching material, built to be internally consistent — the same addresses, users, and morning recur across them so you can practise joining them. The address ranges used (`192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24`) are the documentation ranges reserved for exactly this purpose: they belong to no one, and no real incident is being described.

Two more anatomy lessons hide in that single line. First, **a log line records what the program decided the event *was***. `sshd` wrote "Failed password" because the password check failed; if the same attacker had instead exploited a flaw in `sshd` itself, there might be no such line at all — the witness can only testify in its own vocabulary. Second, **the line's specifics are the pivots**: the address, the account, the port, the minute. Investigation is mostly the art of taking one specific from one line and asking every other log you hold whether it saw that same specific. The SIEM skill calls this *pivoting*, and it is the same move whether the store is a file under your hand or a billion-line index.

## Syslog: the old standard, still everywhere

> **The big idea:** Syslog is the common diary format the Unix world settled on — one line per event, graded by severity, and stamped in a format whose modern form is RFC 5424.

Long before anyone said "observability," Unix machines needed a shared way for every program on the box to write diary entries into common files. The system that emerged is called <mark>syslog</mark>, and it is still the default diary machinery on Linux and on most network devices: the machine runs a syslog service, programs hand it their lines, and it files each line — traditionally into files such as `/var/log/auth.log` (logins and privilege use, on Debian-family systems), `/var/log/secure` (the same diary on Red Hat-family systems), and `/var/log/syslog` or `/var/log/messages` (the general diary).

The diaries you will actually meet first, by family:

| Diary | Where it lives | What it minutes |
|-------|---------------|-----------------|
| Authentication log | `/var/log/auth.log` (Debian family) or `/var/log/secure` (Red Hat family) | Logins, failed logins, `sudo` use — Exhibit A |
| General system log | `/var/log/syslog` or `/var/log/messages` | Services starting, stopping, and complaining |
| Web access log | Commonly `/var/log/nginx/access.log` or `/var/log/apache2/access.log` | One line per request — Exhibit B |
| Web error log | Beside the access log, as `error.log` | What the web server itself found broken |
| Windows event logs | The Security, System, and Application channels, read in Event Viewer | The same three diaries, in Windows dress |

Same anatomy, different filing cabinets. When a hunt moves to a new estate, the first questions are always *which cabinet, which file, forwarded where* — the SIEM skill's source-fluency table is that question asked at professional depth.

Syslog's lasting contribution is the grading scale. Every message carries a **severity** from 0 to 7, and the scale runs *backwards* compared with intuition: the lower the number, the worse the news.

| Severity | Name | In plain words |
|----------|------|----------------|
| 0 | Emergency | The system is unusable |
| 1 | Alert | Act now, or it gets worse |
| 2 | Critical | A critical condition |
| 3 | Error | Something failed |
| 4 | Warning | Something is wrong, or about to be |
| 5 | Notice | Normal, but significant — worth a diary entry |
| 6 | Informational | Ordinary operational chatter |
| 7 | Debug | Detail written for the program's own developers |

Alongside severity, each message carries a *facility* — which family of programs is speaking (mail, kernel, authentication, and so on). The two numbers are packed into one value at the head of a transmitted syslog message, computed as facility × 8 + severity. You will rarely compute it by hand; you will meet it as the number in angle brackets that opens a modern syslog line, and knowing it is arithmetic — not a code to memorise — is enough.

The modern standard form of a syslog message is defined by **RFC 5424**, and here is the same failed login from the previous section, wearing it:

```text
<85>1 2026-03-04T09:14:05.123+07:00 web-01 sshd 2210 ID47 - Failed password for root from 203.0.113.77 port 40244 ssh2
```

Take it apart once, field by field, because this one line teaches the whole format:

- **`<85>`** — the packed value: facility 10 (authentication) × 8, plus severity 5 (Notice) = 85.
- **`1`** — the version of the format.
- **`2026-03-04T09:14:05.123+07:00`** — the timestamp, now complete: year, month, day, time to the millisecond, and the timezone offset (`+07:00`). Compare the traditional line above, which had neither year nor zone — the modern format exists largely to repair exactly that.
- **`web-01`** — the machine. **`sshd`** — the program. **`2210`** — the process ID.
- **`ID47`** — a message ID, a label for the *kind* of event, where the writer provides one.
- **`-`** — a placeholder meaning "no structured data attached," a slot the next section fills.
- **The message itself**, unchanged: the diary entry in words.

> [!NOTE]
> Traditional syslog's missing year and timezone are not trivia. Every January, analysts meet December lines that sort as if they were new; every cross-border investigation meets two machines whose `09:14` are seven hours apart. When you read a traditional-format file, the year and the zone are facts you must supply from context — and write down, because the next reader will need them too.

## Structured logs: when the diary becomes fields

> **The big idea:** A structured log writes the same four bones as named fields, so a machine — not just a person — can search, sort, and count them reliably.

The traditional line's weakness is its strength read backwards: the message is *prose*, and prose is for people. To find every failed login in a million lines, a person can read; a program must guess where the username sits inside the sentence — and every program writes its sentences differently, and occasionally rewords them between versions. The modern answer is the <mark>structured log</mark>: the same event written as named <mark>fields</mark>, most commonly as one JSON object per line. Here is our failed login a third time:

```json
{"ts":"2026-03-04T09:14:05.123+07:00","host":"web-01","app":"sshd","level":"notice","user":"root","src_ip":"203.0.113.77","src_port":40244,"msg":"Failed password for root"}
```

Nothing about the event changed. Everything about its *usability* did:

- The four bones are now labelled: `ts` (when), `host` and `app` (from what), `level` (how serious), and the specifics — `user`, `src_ip`, `src_port` — promoted from inside a sentence to fields of their own, with `msg` keeping the human sentence as a courtesy.
- A program can now *filter exactly*: every line where `user` is `root` and `level` is at least a warning, from any application that uses those field names — no sentence-parsing, no guessing.
- And a program can *count exactly*, which is where log analysis turns from reading into measurement: how many, per source, per hour, per outcome.

The price, and the discipline it demands, is naming. A field name is a local contract: one estate's `src_ip` is another's `source.ip` or `IpAddress`, and the SIEM skill's first warning is that a query copied from elsewhere fails silently against different names. Structured logging does not abolish dialect; it makes dialect *explicit*, written in field names you can inspect instead of sentences you must parse.

> [!WARNING]
> "Structured" describes the container, not the truth. A JSON line can carry a wrong timestamp, a mislabelled field, or a message its writer misunderstood — in perfectly valid JSON. Format makes events *queryable*; it never makes them *correct*. Validation against a second witness — the discipline of both reference skills — applies to the prettiest log exactly as to the scruffiest.

The working tool for JSON logs at the command line is `jq`, a small program that reads JSON and answers questions about it. Two shapes cover most first encounters. Print three fields from every line of a JSON log, as a tidy table:

```bash
jq -r '[.ts, .level, .msg] | @tsv' app.log
```

Keep only the lines whose `level` field says `error`:

```bash
jq 'select(.level == "error")' app.log
```

Every flag there is real and load-bearing: `-r` asks for raw text output instead of quoted JSON strings, `@tsv` formats an array as tab-separated values, and `select(...)` is `jq`'s filter. You will meet `jq` again in the network skill, reading Suricata's JSON alert records — one tool, both raw materials, which is typical of this layer of the craft.

## Exhibit A: a Linux authentication log, read line by line

> **The big idea:** An auth log is a story told in outcomes — accepted, failed, opened, closed — and the story is in the *sequence*, not in any single line.

Theory is over; here is a diary page. The excerpt below is from the authentication log of our invented server `web-01`, on the morning of March 4th. It is the kind of page the SIEM skill's source table describes as proving SSH and privilege activity well. Read it whole first, then we will walk it.

```text
Mar  4 08:57:12 web-01 sshd[2143]: Accepted publickey for bima from 198.51.100.24 port 51234 ssh2: RSA SHA256:k8Kd2mQpXvR4sT7uVwXyZ1aB3cD5eF6gH7jK9mN0pQ2r
Mar  4 08:57:12 web-01 sshd[2143]: pam_unix(sshd:session): session opened for user bima by (uid=0)
Mar  4 09:02:41 web-01 sudo:    bima : TTY=pts/0 ; PWD=/home/bima ; USER=root ; COMMAND=/usr/bin/systemctl restart nginx
Mar  4 09:02:41 web-01 sudo: pam_unix(sudo:session): session opened for user root by bima(uid=1001)
Mar  4 09:14:03 web-01 sshd[2210]: Invalid user admin from 203.0.113.77 port 40218
Mar  4 09:14:03 web-01 sshd[2210]: pam_unix(sshd:auth): authentication failure; logname= uid=0 euid=0 tty=ssh ruser= rhost=203.0.113.77
Mar  4 09:14:05 web-01 sshd[2210]: Failed password for invalid user admin from 203.0.113.77 port 40218 ssh2
Mar  4 09:14:07 web-01 sshd[2212]: Failed password for root from 203.0.113.77 port 40244 ssh2
Mar  4 09:14:09 web-01 sshd[2214]: Failed password for root from 203.0.113.77 port 40271 ssh2
Mar  4 09:14:11 web-01 sshd[2216]: Failed password for root from 203.0.113.77 port 40298 ssh2
Mar  4 09:14:11 web-01 sshd[2216]: Connection closed by authenticating user root 203.0.113.77 port 40298 [preauth]
```

**The legitimate morning (lines 1–4).** At 08:57, a user named `bima` logs in from `198.51.100.24` — and note the method: `Accepted publickey`. No password was guessed or typed; `bima` proved possession of a private key, the passkey idea from chapter 02 wearing work clothes, and the line even records the key's fingerprint (the `SHA256:` string), so an investigator can later ask *which* key, not merely *which account*. The next line is the session opening — the ledger entry being created, in chapter 01's language. Five minutes later, `bima` uses `sudo` — chapter 02's borrowed landlord powers — to restart the web service, and the diary records the full command. This is what healthy administration looks like in a log: a named person, a strong proof, a recorded act of privilege, each step attributable.

**The knock at the door (lines 5–11).** At 09:14 the source changes. An address the morning has not seen — `203.0.113.77` — tries the account name `admin`, which does not exist on this machine (`Invalid user`), and the authentication machinery writes its own line about the failure before `sshd` writes the summary line two seconds later: `Failed password for invalid user admin`. Then the attempts turn to `root` itself: three failures in six seconds, each from a fresh source port (each attempt is its own connection, its own parcel sequence), and then the connection closes *before authentication* — `[preauth]` — the attacker's client giving up or moving on.

Now read the excerpt as an investigator, and notice what the page does and does not prove:

- **It proves attempts, and their outcomes.** Nine lines, one external address, two target accounts, zero successes. The most important fact on the page is a word that never appears from that address: `Accepted`. Everything the address did *failed*.
- **It does not prove who.** `203.0.113.77` is a doorway, not a person — chapter 02's warning about addresses applies to log lines exactly as to packets. The diary records where the attempts arrived *from*, in network terms. Naming a human is other evidence's job.
- **The shape is the signal.** One failure is a typo. A burst of failures, against names including one that does not exist, at machine cadence, from an address with no successful history — that is the shape the SIEM skill's failed-logon patterns count and threshold. You are not yet calling it an attack in a report; you are calling it *a burst worth scoping*: did this address appear anywhere else, against anything else, in the same window? That question is a pivot, and the next exhibit answers it.

The first tool for pages like this is the oldest one: `grep`, which prints the lines of a file that match a pattern. Count the failures before reading them — measurement before narrative:

```bash
grep -c "Failed password" /var/log/auth.log
```

Show only the lines involving the address you are scoping:

```bash
grep "203.0.113.77" /var/log/auth.log
```

And watch a diary being written, live, on a machine you administer:

```bash
tail -f /var/log/auth.log
```

`grep -c` counts matching lines; the plain `grep` prints them; `tail -f` follows the file as new lines arrive. Three commands, no platform, no licence — and on a single host, they answer a surprising share of real first questions. The SIEM exists for the day the question spans a thousand hosts at once; the reading skill is the same.

> [!TIP]
> Read logs in two passes, always: a counting pass first (how many, from whom, over what span), and a reading pass second (the actual lines behind the counts). Counts keep you honest about scale; lines keep you honest about meaning. An analyst who reads first falls in love with a story the counts would have corrected.

## Exhibit B: a web access log, and the shape of a probe

> **The big idea:** A web access log is chapter 01's conversation, minuted — one line per request, with the verdict attached — and a probe is visible as requests that ask for things the site never offered.

The web server keeps a diary too. Its standard costume is the *combined log format*: one line per request, carrying the visitor's address, the moment, the request line from chapter 01 quoted whole, the status code, the size of the answer, the page that led here, and the visitor's claimed browser. Here is the same March 4th morning, from `web-01`'s other hat — it also serves the shop's site:

```text
192.0.2.44 - - [04/Mar/2026:10:02:11 +0700] "GET / HTTP/1.1" 200 4821 "-" "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
192.0.2.44 - - [04/Mar/2026:10:02:12 +0700] "GET /products/shoes HTTP/1.1" 200 7310 "https://www.example-shop.com/" "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
192.0.2.44 - - [04/Mar/2026:10:02:13 +0700] "GET /images/shoes-red.png HTTP/1.1" 200 81234 "https://www.example-shop.com/products/shoes" "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
203.0.113.77 - - [04/Mar/2026:10:15:31 +0700] "GET /wp-login.php HTTP/1.1" 404 153 "-" "curl/8.5.0"
203.0.113.77 - - [04/Mar/2026:10:15:31 +0700] "GET /.env HTTP/1.1" 404 153 "-" "curl/8.5.0"
203.0.113.77 - - [04/Mar/2026:10:15:32 +0700] "GET /admin HTTP/1.1" 404 153 "-" "curl/8.5.0"
203.0.113.77 - - [04/Mar/2026:10:15:32 +0700] "GET /phpmyadmin/ HTTP/1.1" 404 153 "-" "curl/8.5.0"
```

**The normal visit (lines 1–3).** A visitor at `192.0.2.44` asks for the front page (`200`, 4,821 bytes), follows it to the shoes page — note the *referer* field naming the front page as where they came from, exactly the header chapter 01 defined — and the browser then fetches the product image the page referenced. Three requests, one second apart, all successful, all for things the site links to. This is chapter 01's "a page is a crowd" visible in a diary: one human glance, three log lines, and the sequence *makes sense as a person browsing*.

**The probe (lines 4–7).** Then, an hour after its SSH attempts, our address `203.0.113.77` appears at the web door. In two seconds it asks for four things: a WordPress login page, a `.env` file (the file where careless sites keep secrets, in a place no browser should ever be able to fetch), an `/admin` path, and a database-administration tool's front door. Every answer is `404` — this site has none of those things. The claimed browser is `curl/8.5.0` — the command-line tool from chapter 01, honest about being a program, not a person. And the referer is `-`: nothing led here; these requests were aimed, not followed.

Read comparatively, the way this Library insists:

- The visitor's requests follow the site's own links; the prober's requests follow a *checklist of other sites' weaknesses*. `/wp-login.php` on a site that is not WordPress is not browsing; it is asking every door on the street whether it happens to be a particular make of door.
- The visitor's verdicts are `200`; the prober's are uniformly `404`. A run of nothing-but-404s from one source is itself a diary entry about intent: the site kept saying "no such thing," and the asker kept asking for stranger things.
- The pivot joins the exhibits. Same address, same morning: failed passwords at the SSH door at 09:14, checklist requests at the web door at 10:15. Two diaries, kept by two different programs, corroborate one story — a single external actor working through a list. *That* is the moment raw material becomes a finding, and it required no tool more exotic than reading two files with one address in mind.

```diff
- A run of 404 responses means the site is broken
+ A run of 404s from one source, asking for things the site never offered, is the diary recording a probe — the site answered correctly every time
```

> [!IMPORTANT]
> Note what the access log cannot tell you. It minutes requests the *web server* handled. It says nothing about requests the firewall refused before they arrived, nothing about the SSH door (a different program's diary), and nothing about what the visitor did with the pages afterwards. Every log's silence is bounded by its writer's job. Stating that bound, in a report, is not weakness; it is the difference between evidence and folklore.

## What a packet is: the wire's own record

> **The big idea:** A packet is a labelled parcel with a payload inside — addresses on the outside, a port on the label, and the actual content carried as cargo.

Chapter 02 built the packet; this section takes one apart on the bench, because the exhibits that follow need you able to point at each part. A <mark>packet</mark> crossing a wire has three layers of wrapping, each added by one of chapter 02's agreements:

1. **The network wrapping (IP).** The outermost label: the source address and the destination address — which doorway sent this parcel, and which doorway it is for. This is the part routers read, and the part a capture always shows.
2. **The transport wrapping (TCP or UDP).** Inside that, the delivery terms: the source and destination <mark>ports</mark> (which program at each end), and — for TCP, the careful courier — sequence numbers and flags that number the parcels and manage the conversation's opening and closing.
3. **The <mark>payload</mark>.** The cargo itself: a slice of the actual content — part of a DNS question, part of an HTTP request, part of a page coming back. Everything the upper protocols mean lives here, as bytes.

```mermaid
flowchart TD
    A["One packet"]
    B["IP wrapping: source address, destination address"]
    C["Transport wrapping: ports, sequence numbers, flags"]
    D["Payload: a slice of the actual content"]
    A --> B
    B --> C
    C --> D
```

A **<mark>capture</mark>** is a file of such parcels, copied as they crossed a point on the network, each stamped with the moment the observer saw it. The standard file format is called <mark>pcap</mark> (packet capture), and a capture file is the closest thing this field has to a flight recorder: it does not summarise, it does not interpret, and — within what the observer's position allowed it to see — it does not forget. Everything in the next two exhibits is a *reading* of such a file: the same parcels, presented by tools at different levels of helpfulness.

Two honest limits belong here, before the exhibits make captures look omniscient. First, a capture sees only what crossed *its* point: a sensor on the office's way out sees nothing of two office machines talking directly. Second, encryption wraps the payload, not the parcel: under TLS, the labels remain readable — addresses, ports, timing, sizes — while the cargo is sealed, exactly as chapter 01 said. A capture of an HTTPS conversation proves the conversation happened, between whom, for how long, and roughly how much moved. What was *said* stays inside the envelope. The network-monitoring skill builds its whole method on that distinction: metadata first, content only where authorised and possible.

## Exhibit C: reading a capture — a DNS exchange

> **The big idea:** A DNS exchange on the wire is two parcels — a question with a numbered ticket, and an answer carrying the same number — and the capture lets you watch the directory being asked.

Return to chapter 01's first hop. A phone at `192.168.1.23` needs the address of `www.example-shop.com`; its resolver is the home router at `192.168.1.1`. Here is that exchange as `tcpdump`, the capture tool introduced fully in the tools section, prints it. The command that produced this reading was:

```bash
tcpdump -r morning.pcap -nn port 53
```

And the output:

```text
09:31:04.112233 IP 192.168.1.23.53107 > 192.168.1.1.53: 6699+ A? www.example-shop.com. (38)
09:31:04.124716 IP 192.168.1.1.53 > 192.168.1.23.53107: 6699 1/0/0 A 203.0.113.40 (54)
```

Two lines — two packets — and every part is readable with what you now hold:

- **The timestamps** lead, to the microsecond: the question left at `09:31:04.112233`, the answer returned 12 milliseconds later. Captures are the one raw material that routinely speaks in microseconds, because on a wire, that is the scale events live at.
- **The addresses carry their ports fused on**: `192.168.1.23.53107` is the phone, speaking from a temporary port it chose for this question; `192.168.1.1.53` is the router, at port 53 — DNS's customary door, from chapter 01's table. In the answer, the pair reverses exactly, as a reply must.
- **`6699` is the ticket number** — the transaction ID the questioner stamps on its question so the answer can be matched to it. The answer carries the same `6699`. (In hexadecimal this is `0x1a2b`; tools disagree about which costume to show the number in, and recognising the same value in both is a small, real reading skill.)
- **`A?`** is the question in `tcpdump`'s shorthand: "the `A` record — the IPv4 address — for this name?" The `+` marks a flag the questioner set (it welcomes the resolver doing the directory legwork of chapter 01 on its behalf).
- **The answer's `1/0/0`** counts its contents: one answer record, no authority records, no extras — and the answer itself: `A 203.0.113.40`, the same address chapter 01's journey used, arriving now as a captured fact rather than a narration.

The same two packets, asked of `tshark` — Wireshark's command-line twin — with a filter that keeps only DNS traffic:

```bash
tshark -r morning.pcap -Y "dns"
```

```text
    1 0.000000 192.168.1.23 → 192.168.1.1 DNS 74 Standard query 0x1a2b A www.example-shop.com
    2 0.012483 192.168.1.1 → 192.168.1.23 DNS 90 Standard query response 0x1a2b A www.example-shop.com A 203.0.113.40
```

Same parcels, different presentation: frame numbers instead of clock times (the time shown is *since the capture began*), the ticket in hexadecimal, the packet lengths on the wire (74 and 90 bytes). Neither tool is "the truth" and the other a summary; both are readings of one pcap file, and fluency is moving between readings without losing the parcels.

> [!NOTE]
> Notice what DNS's plain form means on the wire: the question and the answer are payload in ordinary, readable form — anyone positioned to capture this traffic reads which names this household looks up, which is precisely the watching chapter 01 warned about, now visible as a concrete exhibit rather than a claim.

## Exhibit D: reading a capture — an HTTP exchange

> **The big idea:** Under the parcels, an HTTP exchange is exactly chapter 01's letter — the capture shows the courier's bookkeeping around it, and then the letter itself.

The phone has its answer and now fetches the shoes page — over plain HTTP in this exhibit, deliberately, so the cargo is readable; the sealed version is discussed at the end. First, the parcels, as `tcpdump` prints the conversation's skeleton:

```text
09:31:05.201441 IP 192.168.1.23.49210 > 203.0.113.40.80: Flags [S], seq 3811224471, length 0
09:31:05.233102 IP 203.0.113.40.80 > 192.168.1.23.49210: Flags [S.], seq 771234881, ack 3811224472, length 0
09:31:05.233388 IP 192.168.1.23.49210 > 203.0.113.40.80: Flags [.], ack 1, length 0
09:31:05.234010 IP 192.168.1.23.49210 > 203.0.113.40.80: Flags [P.], seq 1:187, ack 1, length 186
09:31:05.268540 IP 203.0.113.40.80 > 192.168.1.23.49210: Flags [P.], seq 1:412, ack 187, length 411
```

Read the bookkeeping with chapter 02's courier in mind:

- **Lines 1–3 are the handshake** — the formal greeting before any data moves. `[S]` is the phone's opening parcel (SYN: "let us talk, and my numbering starts here"); `[S.]` is the server's reply (SYN and acknowledgement together — note its `ack` is the phone's starting number plus one, the receipt); `[.]` is the phone's bare acknowledgement. Three parcels, no cargo, and the conversation exists.
- **Line 4 carries the request**: `[P.]` marks a parcel pushing data, and its `length 186` is 186 bytes of cargo — the letter below. From here `tcpdump` switches to relative sequence numbers (`seq 1:187`), counting cargo bytes from the conversation's start, which is why the numbers suddenly look small.
- **Line 5 carries the answer**: 411 bytes of cargo from the server, and its `ack 187` receipts every request byte. Request received whole; answer on its way.

And the cargo itself, which a reading tool can reassemble from the parcels into the letter it always was:

```http
GET /products/shoes HTTP/1.1
Host: www.example-shop.com
User-Agent: Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36
Accept: text/html

HTTP/1.1 200 OK
Content-Type: text/html; charset=utf-8
Content-Length: 411

<!doctype html>
<html>…the page itself…</html>
```

Nothing here is new — that is the point. The request line, the `Host` header, the blank line, the `200`, the `Content-Length` counting the body's bytes (411 — the same 411 the parcel bookkeeping reported; the witnesses agree): chapter 01's anatomy, recovered from the wire by a stranger to the conversation. When a log and a capture disagree about a web exchange, this exhibit is the arbiter's bench: the log says what the server *recorded*; the parcels say what *crossed*.

Now the sealed version, honestly. Had this been HTTPS, the parcels' labels — addresses, ports, timing, the handshake, the sizes — would read exactly as above, and the cargo would be noise to anyone but the two ends. The capture would still prove the visit, its moment, and its weight; it would not yield the letter. Analysts who claim more than that from an encrypted capture are reading tea leaves, and this Library does not.

> [!TIP]
> Practise the two-level reading until it is reflexive: first the bookkeeping (who, which doors, what order, how much, how did it end), and only then the cargo (what was actually said). Most real questions — scanning, beaconing, exfiltration, the shapes in the network skill — are answered entirely at the bookkeeping level, which is why metadata outlives content as evidence.

## The tools in plain words

> **The big idea:** Four tools cover the raw materials — `grep` and `jq` read logs, `tcpdump` captures packets, and Wireshark with its twin `tshark` reads captures — and each filter language belongs to exactly one moment in the work.

The toolkit for this chapter is deliberately small. Professionals reach for these daily, years into their careers; everything fancier is built on top of them.

**`grep`** finds lines. Given a pattern and a file, it prints the lines that match. You have seen its counting form (`-c`) and its plain form. Its one indispensable habit: it is also how you check whether a pattern exists at all before building an argument on its absence.

**`jq`** questions JSON. Given a filter, it prints the parts of each JSON line that match — fields extracted, lines selected, values reshaped, as in the structured-logs section. Where logs are JSON, `jq` is what `grep` is to text.

**`tcpdump`** captures and reads packets from the command line. It takes its instructions in a small, strict language of its own — the *capture filter* — written from primitives like `host`, `net`, `port`, and `portrange`, combined with `and`, `or`, and `not`. Capture a live wire's DNS traffic and print it readably:

```bash
tcpdump -i any -nn port 53
```

- **`-i any`** — listen on every interface this machine has (on a machine with one network connection, naming it directly, as in `-i eth0`, is the same idea).
- **`-nn`** — print numbers as numbers: do not translate addresses into names or ports into service labels. Analysts read raw numbers, because a translation is another machine's claim.
- **`port 53`** — the capture filter: keep only parcels to or from port 53.

Or keep the parcels for later reading, writing them to a pcap file instead of the screen:

```bash
tcpdump -i any -nn -w morning.pcap port 53
```

**`-w`** writes the raw capture to the named file; reading it back is the `tcpdump -r morning.pcap` you saw in Exhibit C. The gate from this chapter's head applies with full force to `-w`: a capture file is other people's traffic, kept.

**Wireshark** is the graphical reader: the same parcels, presented as a list you can sort, colour, and unfold — each packet expandable into its wrappings, field by field, down to the bytes. Its filtering language is the *display filter*: rich, field-based, and applied to a capture that already exists — `dns`, `http.request.method == "POST"`, `ip.addr == 203.0.113.77`. Display filters hide and reveal; they destroy nothing.

**`tshark`** is Wireshark's engine on the command line: same display filters, passed with `-Y`, and field extraction for turning captures into tables:

```bash
tshark -r morning.pcap -Y "http" -T fields -e frame.number -e http.request.method -e http.host -e http.request.uri
```

That prints one line per HTTP request in the capture: its frame number, its method, its host, and its path — Exhibit B's diary, rebuilt from the wire. (`-T fields` selects field-listing output; each `-e` names one field to print.)

| Tool | Raw material | Moment | Its filter language |
|------|--------------|--------|---------------------|
| `grep` | Text logs | Reading | A pattern matched against each line |
| `jq` | JSON logs | Reading | Field paths and `select(...)` tests |
| `tcpdump` | Live wire / pcap files | Capturing and first reading | Capture filters (BPF): `host`, `port`, `net`, `and`, `or`, `not` |
| Wireshark | Pcap files | Reading, visually | Display filters: dissector field names |
| `tshark` | Pcap files | Reading, scriptably | The same display filters, via `-Y` |

> [!WARNING]
> The classic beginner trap lives in that table: a <mark>capture filter</mark> and a <mark>display filter</mark> are different languages, spoken at different moments. The capture filter is applied *as parcels arrive* — what it rejects is gone forever, unrecorded. The display filter is applied *to a finished capture* — what it hides is one keystroke from returning. Paste one language into the other's place and you get either an error or, worse, a silent empty result you mistake for evidence. The network skill states the same rule, because the mistake survives into professional work with embarrassing regularity.

```diff
- Capture filters and display filters are two names for one language
+ Capture filters (BPF) decide what is kept, at capture time; display filters decide what is shown, afterwards — different languages, different moments, and what a capture filter drops can never be recovered
```

```mermaid
flowchart LR
    A["Traffic on the wire"]
    B["Capture filter: what is kept"]
    C["The pcap file: the flight recorder"]
    D["Display filter: what is shown"]
    E["The analyst reads and pivots"]
    A --> B
    B --> C
    C --> D
    D --> E
```

## One morning, three witnesses: building the timeline

> **The big idea:** A timeline is the exhibits re-sorted into one frame — and building one is mostly translation work, done before any storytelling.

You now hold every witness this chapter has introduced. Put them to work together, the way an investigator's first morning with them actually goes. The question on the table: *what did the external address `203.0.113.77` do to `web-01` on March 4th, and in what order?*

The raw material, gathered:

- From the **authentication log** (Exhibit A): nine lines between 09:14:03 and 09:14:11, server-local time, no zone stated — supplied from context: the server keeps Jakarta time, `+07:00`.
- From the **access log** (Exhibit B): four requests between 10:15:31 and 10:15:32, with the zone printed in every line: `+0700`, the same zone without the colon.
- From the **border capture**: parcels for the same address at the SSH door, stamped by the *sensor's* clock, which keeps UTC — the handshake attempts appear there from `02:14:03Z`, and no parcel from that address ever completes a handshake.

Translated into one frame — UTC, the professional default — the morning reads as a single story:

| Time (UTC) | Witness | What it records |
|------------|---------|-----------------|
| 02:14:03 | Auth log + capture | First failed password, for the non-existent user `admin`, from `203.0.113.77` |
| 02:14:07–02:14:11 | Auth log + capture | Three failed passwords for `root`; connection closed before authentication |
| 03:15:31–03:15:32 | Access log | Four checklist requests — `/wp-login.php`, `/.env`, `/admin`, `/phpmyadmin/` — each answered `404` |
| (whole window) | All three | No `Accepted` line; no completed SSH handshake; no `200` for that address |

Three properties of this little table are the whole method in miniature. First, **the translation came before the story**: untranslated, the capture seemed to describe a different, earlier incident, and the access log a later one — three mornings instead of one. Second, **each row names its witness**, because a timeline entry without a source is an assertion, and the next analyst must be able to re-derive every row. Third, **the last row is a scoped absence**, stated with its window and its witnesses — the subject of the section after next, and the difference between this table and a rumour.

Notice, too, what the timeline does *not* contain: `bima`'s legitimate login at 08:57 local (`01:57` UTC) sits outside the question asked, so it is not in the table — a timeline answers a framed question, it does not retell the whole diary. And the framing itself, the mandate that entitles you to these diaries at all, is chapter 03's and the gate's business, settled before the first line was read.

## Time and timezones: the eternal trap

> **The big idea:** Every timestamp is a claim made by one machine's clock, in one machine's timezone — and two claims can only be compared after both are translated to a common frame.

Ask veterans what has burned the most investigation hours across their careers and clocks will outrank malware. The trap has four teeth, and this chapter's exhibits were built to show each one:

1. **Missing pieces.** The traditional syslog line carries no year and no timezone. Exhibit A's `Mar  4 09:14:05` is complete only inside a context someone must supply: which year, whose 09:14. RFC 5424's timestamp and the access log's `[04/Mar/2026:10:02:11 +0700]` are the repairs — Exhibit B's diary states its zone outright.
2. **Different zones, same wall-clock reading.** `web-01` keeps local time in Jakarta (`+07:00`). A cloud service logging in <mark>UTC</mark> — the world's reference zone, the `Z` at the end of timestamps like `2026-03-04T02:14:05Z` — records the *same instant* as Exhibit A's failed login as `02:14:05`. An analyst who lines the two diaries up by their printed numbers concludes the events are seven hours apart. They are the same event. Every cross-source timeline begins by translating every timestamp into one frame — professionals default to UTC — and writing the translation down.
3. **Clocks that drift.** A timestamp is only as good as the machine's clock. Machines keep their clocks honest by synchronising against time services (the protocol is NTP, met in chapter 02's deeper section); a machine whose synchronisation has failed writes a diary that is uniformly, confidently wrong by its drift — every line shifted by the same lie. Correlating it against a capture (whose clock is the *sensor's*) produces near-misses everywhere: events that almost line up, off by a constant. A constant offset is a clock's confession.
4. **Ordering inside the instant.** Two lines with the same second are not simultaneous in any useful sense; diaries order by writing, captures order by microseconds. When the story turns on *which came first*, the second-resolution diary cannot arbitrate — the capture, or a finer-grained log, must.

The disciplines that keep time honest are unglamorous and absolute: record the timezone of every source you quote; convert to one frame before comparing; prefer sources that state their zone in the line; treat a source that cannot state its zone as a source whose times are approximate; and check a machine's clock against a known event — a *canary*, in the reference skills' word — before building a timeline on it. A known traffic moment, found in both the log and the capture at matching translated times, proves the frames agree. If the canary cannot be found, the timeline is wrong somewhere, not the canary.

> [!WARNING]
> The most dangerous timestamp is the plausible one. A diary seven hours off does not look broken; it looks like a quiet morning. Timelines in reports must state their frame — "all times UTC, converted from the server's +07:00 local" — because the reader who skips that sentence will rebuild your story in the wrong order and never notice.

## When there is no line: absence as evidence

> **The big idea:** A missing log line proves exactly one thing — that this source, in this window, under this configuration, recorded nothing — and every word of that sentence is a condition that must be checked before the absence means anything.

Both reference skills plant their flag on this ground, and a foundations chapter must state it as carefully as they do. **Absence of results is not evidence of absence.** A search that returns nothing has many possible authors, and the interesting event's non-occurrence is only one of them:

- **The source was never watching.** The program does not log that class of event at all, or logs it only at a verbosity nobody enabled. `sshd` cannot testify about web requests; a web server with its access log disabled has nothing to tell you, however busy its morning was.
- **The watcher was blind for a while.** The disk filled and lines were dropped; the shipping to the central store broke on Tuesday and nobody noticed until Friday; the sensor's position never saw that segment's traffic at all.
- **Retention expired.** Logs are kept for a span and then deleted, by policy and by physics. A question about last March, asked of a store that keeps ninety days, has a known answer — *unknown* — and presenting its empty result as a negative is a fabrication, however honest the search felt.
- **The query was wrong.** A field name from the wrong dialect, a timezone conversion applied twice, a window drawn around the wrong morning. The canary discipline exists precisely to catch this author: search first for one event you *know* is in the data. If the canary is missing, the search is broken — full stop — and every negative it produced is void.
- **The clock moved the event.** Late-arriving lines, indexed under a different time than they bear, sitting just outside the window's edge. Windows have edges; check them before concluding.

And one more author, the darkest: **the diary was edited.** A compromised machine's local log is a document its attacker can rewrite. This is why chapter 02's rule — ship lines promptly to a store the machine cannot touch — is an evidence rule and not a housekeeping preference, and why investigators compare a machine's diary against witnesses it cannot reach: the capture at the border, the central store's copy, the other end's diary of the same conversation.

Stated positively, the professional negative sounds like this: *"The central store's copy of `web-01`'s authentication log, which retains 180 days and was verified flowing for the window, contains no `Accepted` line for that address between 09:00 and 11:00 local; the border capture for the same window, converted to the same frame, shows no completed SSH handshake from it either."* Every clause is a checked condition. A negative written that way is a finding. A bare "we found nothing" is a hope.

> [!IMPORTANT]
> Learn the sentence shape and refuse all others: **searched** *what*, **where**, over **which window**, in **which time frame**, with **which known gaps**. An absence claim missing any of the five is not yet a claim — it is a draft.

## Misconceptions this chapter retires

> **The big idea:** A log is testimony, a capture is a photograph, and neither is the event itself — confusing the record with the reality is the beginner's root error.

- **"The log is what happened."** The log is what one program *recorded* about what happened, in its vocabulary, on its clock. Usually faithful; never the event itself.
- **"If it mattered, it would be logged."** Programs log what their authors taught them to notice. Whole classes of events leave no line anywhere until someone adds the instrumentation.

```diff
- If it is not in the log, it did not happen
+ Absence proves only that this source, in this window, with this clock and this coverage, recorded nothing — check the source, the retention, and the query before it means more
```

- **"Severity tells me what to worry about."** Severity is the writing program's opinion, set by its author, for its author's idea of a normal day. A `Notice` about the landlord account from a strange address outranks a screen of `Error`s from a flaky printer.
- **"The capture shows everything."** The capture shows everything that crossed *its point*, in the form the wire carried — labels always, cargo only when unsealed, and nothing at all from segments it cannot see.
- **"Timestamps are timestamps."** Each is one clock's claim in one zone's costume. Untranslated comparison is fiction with numbers in it.
- **"Deleting the local log deletes the event."** It deletes one copy of one witness's testimony — and the deletion itself, against the central store's intact copy and the gap it leaves, is often the loudest line in the diary.

## The chapter in one page

> **The big idea:** Logs are testimony and packets are photographs — read both against their four questions, translate their times before comparing them, and scope every silence.

- A **log** is a machine's diary: one timestamped line per event, written contemporaneously by the program it happened to. A **packet capture** is the wire's flight recorder: parcels copied by an observer, uninterpreted.
- Every log line has four bones: **when** (timestamp), **from what** (host and program), **how serious** (severity), and **what happened** (message or fields).
- **Syslog** is the common diary system; its severity scale runs 0 (Emergency) to 7 (Debug), *downhill toward worse*. Its modern message form is **RFC 5424**, which repairs the traditional format's missing year and timezone.
- **Structured logs** write the same event as named fields — usually JSON — trading prose for exact filtering and counting, at the price of field-name dialects. `jq` reads them; `grep` reads text.
- An **auth log** tells its story in outcomes and sequences: `Accepted` against `Failed`, the burst's shape against the single typo. A **web access log** minutes chapter 01's conversation; a probe shows as aimed requests for things the site never offered, answered `404`.
- A **packet** is wrappings around cargo: IP addresses outside, ports and delivery terms inside, the payload within. Captures prove labels, timing, and volume always — and content only where it crossed unsealed.
- The tools are few: `tcpdump` captures (capture filters, BPF, applied at the wire), Wireshark and `tshark` read (display filters, applied afterwards), and the two languages are never interchangeable.
- **Time** is the eternal trap: zones, missing years, drifting clocks. Translate everything to one frame — UTC by default — and prove the frame with a canary before building a timeline.
- **Absence** is a scoped statement or it is nothing: source, store, window, frame, gaps. "Not in the log" never means "did not happen" until all five are checked.

## Questions to sit with

> **The big idea:** If you can scope a negative and translate a timestamp without reaching for notes, the raw materials are yours to read.

- Exhibit A shows nine lines about `203.0.113.77` and no `Accepted`. State, in the five-part shape this chapter taught, exactly what that absence does and does not establish — then name the two other witnesses you would consult before writing it in a report.
- The auth log says the failures happened at 09:14; a cloud console shows the same events at 02:14. Neither is wrong. Explain, in plain words, what each clock is claiming and what you would write at the top of your timeline.
- A colleague captures traffic with the filter `port 53` and later complains the capture contains no web traffic to analyse. Which moment's language did they misunderstand, and why can no display filter repair it?
- In Exhibit B, which single field most cheaply separates the visitor from the prober — and what would you say in a report about why that field can be lied about, and why it is still worth recording?
- Your SIEM search for a known test login returns nothing. List the authors of that nothing, in the order you would check them, and say what single test eliminates the most authors at once.
- A server's local auth log is empty for the whole of March 4th, while the central store holds its lines for that day. Write the two competing explanations, and the one check that separates them.
- Why does this chapter insist a capture is a *photograph* and a log *testimony* — and which of the two would you trust about whether a connection happened at all? Which about what the server *decided*?

## Sources & references

> **The big idea:** The formats are standardised in the open — RFC 5424 for syslog, the tools' own documentation for the tools — and the two reference skills are this chapter's working-depth continuation.

- RFC 5424, *The Syslog Protocol* — the modern syslog message format, severity and facility values, and the timestamp form used in this chapter: https://www.rfc-editor.org/rfc/rfc5424
- RFC 3164, *The BSD Syslog Protocol* — the historical document describing the traditional format the modern standard replaced: https://www.rfc-editor.org/rfc/rfc3164
- RFC 5737, *IPv4 Address Blocks Reserved for Documentation* — the `192.0.2.0/24`, `198.51.100.0/24`, and `203.0.113.0/24` ranges this chapter's exhibits are built from: https://www.rfc-editor.org/rfc/rfc5737
- The tcpdump and libpcap project, *tcpdump man page* and the pcap-filter expression reference — the primary documentation for capture filters and every flag used in this chapter: https://www.tcpdump.org/manpages/tcpdump.1.html and https://www.tcpdump.org/manpages/pcap-filter.7.html
- Wireshark project, *Wireshark User's Guide* and the display-filter reference — the primary documentation for Wireshark and `tshark`, their flags, and their filter fields: https://www.wireshark.org/docs/wsug_html_chunked/ and https://www.wireshark.org/docs/dfref/
- `jq` manual — the primary documentation for the JSON filter language used in this chapter: https://jqlang.org/manual/
- The Linux man pages for `grep`, `tail`, and `sshd`, and the `auth.log` / `secure` conventions of the Debian and Red Hat families — primary documentation for the text tools and the authentication diary.
- Muse-Red, [`Arsenal/security-operations/siem-log-analysis/SKILL.md`](../Arsenal/security-operations/siem-log-analysis/SKILL.md) — the operator reference for query-driven log analysis this chapter founds.
- Muse-Red, [`Arsenal/security-operations/network-security-monitoring/SKILL.md`](../Arsenal/security-operations/network-security-monitoring/SKILL.md) — the operator reference for Zeek, Suricata, flow data, and packet work this chapter founds.

A note on using these sources well: the RFCs define the formats; the tools' own manuals define the flags, and any command in this chapter can be checked against them line by line. Where a blog post and a man page disagree about a flag, the man page is right.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
