---
name: phishing-campaigns
description: Design, run, and measure authorized phishing simulation campaigns against a named in-scope test population, with discard-only credential pages and no-blame aggregate reporting.
---

# Phishing Campaigns

Authorized phishing simulation only: design, infrastructure, and measurement for a named test population, with simulated pages that discard secrets and results reported in aggregate without blame.

## Overview
**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>

> **The principle:** A phishing simulation is a measurement exercise, not a trap. Its purpose is to answer specific, pre-agreed questions about how an organization detects, reports, and responds to deceptive mail, and how its technical controls perform against realistic lures. It is not a test of individual worth, and it must never be run as one.

This skill covers the full life cycle of a simulation campaign:

- Campaign design: objectives, hypotheses, population, and timing.
- Pretext design within strict ethical boundaries.
- Infrastructure: sending domains, landing pages, and telemetry.
- Delivery, monitoring, and safe early termination.
- Measurement: rates, comparisons, and statistical honesty.
- Reporting: aggregate, no-blame, and control-focused.
- Follow-up: training, control tuning, and re-test planning.

The defining safety properties of every campaign in this skill:

- Named population only. Every recipient is listed or described
  precisely in the scope record before the first message is sent.
  No address discovered mid-campaign is added without a written
  scope amendment.
- Simulated credential pages discard secrets. A landing page may
  record that a submission event occurred, and which campaign and
  template it belonged to. It must not store, log, transmit, or
  display the password or other secret a person typed. The form
  fields are emptied in memory and the value is dropped before any
  storage or network call that persists data.
- No real account is ever touched. A submission never attempts a
  sign-in against a real identity provider, never validates the
  typed value, and never replays it anywhere.
- No-blame reporting. Results are reported by group, department,
  template, and control outcome. Individual names appear only in a
  restricted handling list used to offer support and training, and
  only where the sponsor's policy, agreed in advance, allows it.
  Names never appear in the headline report, the slide deck, or any
  disciplinary process fed by this exercise.
- Banned pretext themes are absolute. No health, family, or
  payroll-emergency lures, ever, regardless of expected realism
  or click rate. The full banned list is in the Techniques and
  Authorization sections and is not negotiable per campaign.

What a campaign may legitimately measure:

- Delivery rate: how much test mail passed gateway controls.
- Open and click behaviour at aggregate level, with the known
  limits of open tracking stated plainly.
- Report rate: how many recipients used the report button or the
  agreed reporting channel, and how fast.
- Time to first report, and time to defensive action after it.
- Submission events on a simulated page, as an event count only.
- Repeat behaviour across campaigns, reported as group trends.
- Control gaps: authentication failures, missing banners, broken
  reporting paths, or allow-list mistakes the campaign exposed.

What a campaign may not be used for: ranking or disciplining
individuals, harvesting usable credentials or tokens, testing
personal mailboxes or devices, measuring anyone outside the named
population, or justifying a purchase with unsupported numbers.

Core principles:

1. The sponsor authorizes, the population list bounds, and the
   banned-theme list constrains every creative decision.
2. Measure the system first: controls, reporting paths, and
   response times matter more than any single click.
3. The safest page is the one that cannot keep a secret even if
   its code is later misconfigured; discard by design, not policy.
4. A click is data about a moment, not a verdict on a person.
5. If the campaign harms trust, it has failed even if every
   metric looks impressive.

## When to use

Use this skill when:

- A sponsor has commissioned a phishing simulation in writing and
  wants campaign design, delivery, and measurement done properly.
- A security team wants to validate mail gateway controls, external
  sender banners, link rewriting, and the user reporting path with
  realistic but bounded test mail.
- An organization needs a baseline before training, and a repeat
  measurement after it, using comparable templates and populations.
- A red team engagement includes a social engineering phase that
  is limited to simulation, with no real credential capture.
- A defender wants to test incident response: how fast a reported
  simulated phish is triaged, scoped, and closed.

Do not use this skill when:

- There is no written authorization naming the population, the
  sending window, and the sponsor who can stop the campaign.
- The request is to phish real victims, customers, or a competitor.
- The request requires capturing, storing, or reusing real
  passwords, one-time codes, or session tokens.
- The proposed lure depends on a banned theme: health scares,
  family emergencies, payroll or benefits emergencies, bereavement,
  disciplinary threats, or similar distress-based pressure.
- The population includes people in a known vulnerable moment and
  the sponsor will not exclude them.
- The results are intended for individual discipline or ranking.
- Required legal, works-council, union, or privacy review has not
  been completed.

If any "do not use" condition appears mid-campaign, pause delivery,
preserve evidence of what was sent, and escalate to the sponsor.

## Authorization & scope

> [!CAUTION]
> **Authorization gate.** Record target, scope, and permission BEFORE any active step. No
> domain is registered, no template is built for sending, and no test
> message is sent until the scope record below is complete and signed
> off by the sponsor named in it.

The scope record must contain:

| Field | Required content |
|---|---|
| Sponsor | Named person with authority to start, pause, and stop |
| Requesting team | Team commissioning the work and its contact route |
| Purpose | The questions the campaign must answer, stated plainly |
| Population | Named list or precise rule defining every recipient |
| Population size | Count, and how the count was derived |
| Exclusions | Groups and individuals who must never receive test mail |
| Channels | Mail only, or also message or voice if separately agreed |
| Sending window | Dates, times, time zone, and blackout periods |
| Volume limits | Maximum messages per hour, per day, and in total |
| Pretext themes | Approved theme list, checked against the banned list |
| Landing behaviour | Event-only recording, secret discard confirmed |
| Data handling | What is stored, where, for how long, and who can see it |
| Reporting model | Aggregate reporting confirmed, name handling defined |
| Stop authority | Who can halt the campaign and by what signal |
| Support route | Where a distressed or confused recipient can get help |
| Approvals | Privacy, legal, HR, or worker-representative sign-off |
| Retention | When raw logs are deleted and what summary is kept |

Authorization rules:

- Verbal approval is not authorization. Keep the signed or
  ticket-approved record with the campaign evidence.
- The population rule must be testable: an auditor should be able
  to take the rule and reproduce exactly the recipient list.
- Contractors, interns, executives, and new joiners are in scope
  only if the record names their group explicitly.
- Personal addresses are out of scope by default. A work address
  forwarded to a personal inbox is still one delivery, recorded as
  such; do not follow it further.
- Sending domains and landing domains must be owned or controlled
  by the engagement, registered for the purpose, and retired or
  repurposed only after the campaign closes.
- Lookalike domains that impersonate a real third-party brand for
  delivery to the public are out of scope. Internal simulation
  domains should be clearly owned by the programme and resolvable
  to programme infrastructure only.
- Any scope change after launch (more recipients, a new theme, a
  longer window) needs a written amendment approved before it is
  used, not a chat message after the fact.
- The stop signal must be rehearsed: the operator sending mail
  must know exactly which action halts delivery within minutes.

Pre-launch authorization checks:

- [ ] Scope record complete, approved, and stored with evidence.
- [ ] Recipient list generated from the recorded rule and counted.
- [ ] Exclusion list applied and spot-checked by a second person.
- [ ] Banned-theme review signed off for every template.
- [ ] Landing page discard behaviour tested and evidenced.
- [ ] Reporting path (button, mailbox, phone route) tested live.
- [ ] Support route staffed for the full sending window.
- [ ] Stop procedure rehearsed with the actual operator.
- [ ] Privacy and retention terms match the record.

## Workflow

Phase 1 - Define the questions

1. Write the two or three questions the campaign must answer, for
   example: "Do recipients report faster than last quarter?" or
   "Does the gateway rewrite and detonate simulated links?"
2. Turn each question into a measurable outcome and a threshold
   agreed with the sponsor before any template exists.
3. Decide what decision each outcome will drive: training, control
   tuning, reporting-path fixes, or no action. If no decision
   follows from a metric, drop the metric.
4. Record confounders in advance: holidays, real incidents, major
   announcements, and system migrations that could distort rates.

Phase 2 - Define and freeze the population

1. Generate the recipient list from the recorded population rule.
2. Apply exclusions, deduplicate addresses, and remove leavers,
   shared mailboxes, service accounts, and distribution lists that
   would expand delivery beyond named people.
3. Segment the population only into groups large enough that
   aggregate reporting cannot identify an individual. Small teams
   are merged into larger reporting groups.
4. Freeze the list, hash or version it, and store it as evidence.
   Any later change is a scope amendment.

Phase 3 - Design templates within the theme rules

1. Draft templates only from the approved theme list.
2. Match realism to the question: a control test may need only a
   plain, plausible message; a reporting test needs a message a
   careful person could reasonably flag.
3. Keep pressure low: no countdown threats, no punishment language,
   no fabricated authority over pay, benefits, health, or family.
4. Include no real branding assets beyond what the sponsor permits
   for internal simulation, and never impersonate an external
   authority such as a bank, tax office, or health provider.
5. Have every template reviewed by a second person against the
   banned-theme list and the tone rules, and record the review.

Phase 4 - Build infrastructure

1. Register or allocate sending and landing domains owned by the
   programme, with correct DNS authentication for the test setup
   the sponsor agreed (see Techniques for the deliberate choices).
2. Configure the sending platform with rate limits matching the
   scope record, plus a single-action halt.
3. Build landing pages that record events only, discard secrets by
   design, show an immediate, kind debrief message, and route the
   person to support and training resources.
4. Add campaign identifiers to links and messages so every event
   can be attributed to campaign, template, and segment without
   needing personal data in the link itself.
5. Test the full path with seed accounts inside the test team:
   delivery, rendering, click, landing, debrief, and reporting.

Phase 5 - Pilot

1. Send to a small pilot group drawn from the test team and any
   sponsor-nominated friendly recipients, never to the live
   population as a surprise pilot.
2. Verify telemetry: deliveries, bounces, clicks, report events,
   and landing events reconcile with what was sent.
3. Verify the discard property again under pilot load, including
   logs, analytics, error reporting, and form backends.
4. Fix defects, re-test, and record the pilot outcome. A failed
   pilot stops the schedule; it does not compress it.

Phase 6 - Deliver in controlled waves

1. Send in waves sized to the support and response capacity, not
   in one blast, unless the question specifically requires a
   single-wave design and the sponsor accepted the support load.
2. Monitor delivery, complaints, help-desk volume, and report
   rates live during each wave.
3. Pause immediately on: delivery outside the population, a real
   incident colliding with the simulation, distress signals, or
   any sign that secrets are being recorded anywhere.
4. Log every pause, resume, and deviation with time and reason.

Phase 7 - Measure honestly

1. Compute rates from the frozen population and confirmed
   deliveries, not from the raw send count.
2. Separate delivered, opened (with tracking limits stated),
   clicked, reported, and submitted-event rates.
3. Compare like with like across campaigns: same population type,
   similar template difficulty, similar timing.
4. Report uncertainty: small segments get wide ranges or are not
   reported as separate numbers at all.
5. Record control outcomes alongside human outcomes: gateway
   verdicts, banner presence, link detonation, and triage times.

Phase 8 - Report without blame

1. Lead with the questions from Phase 1 and answer each directly.
2. Present aggregate results by segment, template, and control.
3. Describe behaviour in neutral language: "the message was
   reported by X percent within one hour", never labels for people.
4. Include what the organization should change: controls, reporting
   path, training content, and template difficulty next time.
5. Deliver the restricted handling list, if one exists, only via
   the route and to the people named in the scope record.

Phase 9 - Close, clean up, and retain correctly

1. Stop all sending, disable landing forms, and keep debrief pages
   reachable for late visitors for an agreed grace period.
2. Export and verify the evidence set, then delete raw event logs
   and any handling list on the recorded retention schedule.
3. Retire or quarantine domains so a third party cannot reuse
   them to phish for real.
4. Hold a short retrospective on what the numbers do and do not
   mean, and what the next campaign should change.

## Techniques

Template themes: approved, conditional, and banned

| Theme | Status | Notes |
|---|---|---|
| Shared document notification | Approved | Generic, low pressure, tests click and report behaviour |
| Meeting or calendar update | Approved | Plausible in office context, no urgency fabrication |
| IT maintenance notice | Approved | Only if it does not ask for secrets on a tight deadline |
| Training or policy reminder | Approved | Good for reporting-path tests |
| Delivery or facilities notice | Approved | Neutral operational pretext, low emotional load |
| Password expiry notice | Conditional | Only with discard-only page and sponsor approval |
| Sign-in alert mimic | Conditional | Tests detection; debrief must explain the real alert route |
| Vendor invoice or payment topic | Conditional | Internal process topic only, no real supplier impersonation |
| Executive request | Conditional | Use sparingly; high realism, high misuse risk if leaked |
| Health or medical scare | Banned | No illness, test result, vaccination, or exposure lures |
| Family emergency | Banned | No injured, missing, or distressed relative pretexts |
| Payroll or benefits emergency | Banned | No pay-stops-tonight, lost benefits, or bonus panic lures |
| Bereavement | Banned | No death notices or funeral-related pretexts |
| Discipline or termination threat | Banned | No HR action, investigation, or dismissal pressure |
| Legal or police threat | Banned | No warrants, fines, or court-action pressure |
| Charity or disaster appeal | Banned | No exploitation of real disasters or relief appeals |
| Romance or personal relationship | Banned | No dating, gift, or personal favour pretexts |

Difficulty calibration:

| Level | Characteristics | Best used to measure |
|---|---|---|
| Easy | Generic greeting, visible sender mismatch, plain text | Baseline reporting behaviour |
| Moderate | Correct names, plausible internal topic, clean formatting | Everyday detection and reporting |
| Hard | Well-matched context, subtle sender cues, realistic thread | Control depth and careful reporting |
| Targeted variant | Role-relevant content for a named in-scope group | Group-specific process risk |

Never raise difficulty by raising emotional pressure. Difficulty
comes from realism of context and subtlety of cues, not distress.

Infrastructure choices:

| Element | Sound practice | Avoid |
|---|---|---|
| Sending domain | Programme-owned, aged where possible, documented | Fresh lookalike of a real external brand |
| Mail authentication | Deliberate SPF, DKIM, DMARC posture recorded per test goal | Accidental failures that invalidate the question |
| Landing domain | Programme-owned, TLS enabled, clearly logged | Domains resembling real sign-in portals for the public |
| Landing page | Event-only, discard by design, instant debrief | Any storage, analytics, or logging of typed secrets |
| Tracking | Campaign and template IDs, segment-level reporting | Per-person public leaderboards or exposure |
| Rate control | Platform limits matching the scope record | Unthrottled bulk sending |
| Halt mechanism | One action, rehearsed, available to operator and sponsor | Halt that depends on one unavailable person |

Authentication posture is a design variable, stated in advance:

| Posture | What it tests | Caution |
|---|---|---|
| Fully aligned mail | User behaviour and reporting, controls permitting delivery | Do not claim gateway weakness from aligned test mail |
| Misaligned sender | Gateway enforcement of authentication policy | Record exactly which check fails and why |
| Display-name mismatch | Banner and user detection of impersonation cues | Keep the real domain visibly different, not deceptive |
| Reply-to divergence | Process checks before replying with information | Never collect real sensitive replies; auto-respond safely |

Measurement definitions, fixed before launch:

| Metric | Definition | Known limit |
|---|---|---|
| Delivery rate | Delivered divided by sent to the frozen population | Gateway silent drops may be invisible |
| Click rate | Unique clickers divided by delivered | Scanners and previews inflate clicks |
| Report rate | Unique reporters divided by delivered | Depends on how easy reporting is; that is part of the test |
| Time to first report | First report time minus first delivery time | One fast reporter can mask a slow majority |
| Submission-event rate | Submission events divided by landing visits | An event is not a captured credential; none exists |
| Repeat trend | Group rate change across comparable campaigns | Only valid when difficulty is comparable |
| Control block rate | Messages blocked or quarantined divided by sent | Verdict labels differ between gateways |

Debrief design (shown immediately after any landing interaction):

| Element | Requirement |
|---|---|
| Tone | Kind, brief, and free of blame or mockery |
| Disclosure | States plainly that this was an authorized simulation |
| Education | Names the cues that identified the message |
| Next step | Links to short training and the real reporting route |
| Support | Gives a contact for questions or distress |
| Data note | States that no typed secret was stored or used |

## Deep dive: Browser-in-the-browser (BitB) phishing

Browser-in-the-browser (BitB) is a credential-phishing technique
in which the "browser window" the victim interacts with is not a
window at all: it is HTML, CSS, and JavaScript rendered inside the
attacker's page, drawn to imitate a real browser popup complete
with its own title bar, window controls, padlock icon, and an
address bar showing the legitimate service's URL. The technique
was disclosed and named by the penetration tester and security
researcher who publishes as mr.d0x, in a write-up and template
release in March 2022 aimed at the popup single sign-on (SSO)
flows used by "Sign in with Google", "Sign in with Microsoft",
and similar buttons. Honest attribution matters here: mr.d0x
himself noted the underlying trick was not wholly new, and
Zscaler had already documented an in-the-wild variant in
February 2020, where fake gaming sites used a drawn-on browser
frame to steal Steam credentials. What the 2022 disclosure
changed was availability: polished, ready-made templates turned
an occasional trick into a reusable kit component.

This section exists for two authorized purposes only: emulating
the technique inside a scoped simulation programme, and teaching
the detection habits that defeat it. It follows the same rules
as the rest of this skill. A BitB page used in a simulation is a
simulated credential page: it records the submission event and
discards anything typed, exactly like every other landing page
in this skill, and it is shown only to the named population.

Why the technique exists: the SSO popup problem

Modern SSO deliberately trains users to accept a small,
separate-looking authentication window. The relying site never
sees the password; the identity provider's window appears, the
user authenticates there, and the window closes. Years of this
design have built a strong, mostly correct user habit: "the
little popup with the provider's address is the safe place to
type my password." BitB attacks the habit, not the protocol.
Nothing about OAuth or the provider is broken. The attacker
simply draws a picture of the safe place inside an unsafe page,
and the habit does the rest.

Anatomy of the fake window:

| Component | How it is faked | What the victim believes |
|---|---|---|
| Title bar | A styled div with the service name and favicon | This is a separate application window |
| Window controls | Drawn minimize, maximize, and close glyphs; the close glyph usually just hides the element | The window behaves like an OS window |
| Padlock icon | An inline image or SVG in the fake address bar | The connection is genuine and encrypted to the shown domain |
| Address bar | A non-editable text element showing the real provider's URL, correctly spelled | The URL has been inspected and is legitimate |
| Page content | An iframe or inline markup hosting the cloned sign-in form | The provider's real page is loaded |
| Drag behaviour | JavaScript drag handlers on the fake title bar | The window can be moved, like a real one |
| Focus and stacking | CSS z-index and shadow inside the parent page | The window sits "above" the page, like a real popup |

The popup-window construction, in its two common forms:

| Form | Construction | Fidelity notes |
|---|---|---|
| Pure in-page replica | No real popup is opened. Clicking "Sign in with ..." reveals the fake window element inside the lure page | This is the original mr.d0x form. Simplest to build, and the form used by the published templates |
| Real popup, fake interior | A script calls window.open with minimal browser chrome to spawn a genuine but bare popup, and the popup's document itself contains a second, drawn-on window frame with the trusted URL | The outer window is real, which survives some casual checks; the chrome the victim actually reads is still drawn inside it. The real popup's own address (the attacker's domain) is suppressed or visually de-emphasized by the inner replica |

Per-OS templates: the published mr.d0x templates covered Google
Chrome on Windows and on macOS, each in light-mode and dark-mode
variants, because the chrome being imitated differs by platform:

| Platform variant | Details that must match |
|---|---|
| Windows Chrome | Square window controls at top right (minimize, maximize, close), Windows-style title bar and address bar metrics |
| macOS Chrome | Round red, yellow, and green "traffic light" controls at top left, macOS title bar spacing and typography |
| Light mode | Pale title and address bars, dark text |
| Dark mode | Near-black title bar, dark grey address bar, light text; must match the victim's actual browser theme or the mismatch itself becomes a cue |

Template mechanics worth knowing for detection work: the
original templates are parameterized with placeholder values for
the window title, the displayed domain name, the displayed URL
path, and the phishing link loaded into the content iframe.
Swapping four values re-skins the same frame for a different
provider, which is why the same visual frame recurs across
unrelated campaigns in incident reporting.

A complete, working minimal replica

The page below is a genuinely functional BitB replica of the
kind used in awareness demonstrations: a lure page, a "Sign in"
button, and a draggable fake Chrome window on Windows styling
whose form discards everything typed and immediately shows the
simulation debrief, per this skill's landing-page rules. It is
one self-contained HTML file with no external dependencies. In a
real campaign it would be skinned to the approved template and
hosted on programme infrastructure; it is reproduced here so
operators and trainers can see exactly what the technique is
made of — and so trainees can practise the detection tests
further down against a window that really is fake.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Shared document - sign in required</title>
<style>
  body { font-family: Arial, sans-serif; background: #f4f4f4;
         margin: 0; padding: 40px; }
  .card { background: #fff; max-width: 520px; margin: 0 auto;
          padding: 32px; border-radius: 8px;
          box-shadow: 0 1px 4px rgba(0,0,0,.2); }
  .sso { display: block; width: 100%; padding: 10px;
         font-size: 15px; cursor: pointer; background: #fff;
         border: 1px solid #dadce0; border-radius: 4px; }
  /* --- Fake Chrome window (Windows, light mode) --- */
  #bitb { display: none; position: absolute; top: 90px;
          left: 50%; margin-left: -210px; width: 420px;
          background: #fff; border: 1px solid #9e9e9e;
          border-radius: 8px 8px 0 0;
          box-shadow: 0 8px 32px rgba(0,0,0,.45);
          user-select: none; }
  #bitb-title { display: flex; align-items: center;
          background: #dee1e6; height: 40px; padding: 0 8px;
          border-radius: 8px 8px 0 0; cursor: move;
          font-size: 13px; color: #202124; }
  #bitb-title img { width: 16px; height: 16px; margin-right: 8px; }
  #bitb-title .spacer { flex: 1; }
  .ctl { width: 44px; text-align: center; font-size: 14px;
         cursor: pointer; }
  .ctl:hover { background: #c6c9cd; }
  .ctl.close:hover { background: #e81123; color: #fff; }
  #bitb-urlbar { display: flex; align-items: center; gap: 8px;
          background: #f1f3f4; margin: 8px; padding: 7px 12px;
          border-radius: 16px; font-size: 13px; color: #202124; }
  #bitb-urlbar svg { flex: none; }
  #bitb-body { padding: 28px 36px 36px; user-select: text; }
  #bitb-body h1 { font-size: 22px; font-weight: 400;
          margin: 0 0 6px; }
  #bitb-body p { color: #5f6368; font-size: 14px; margin: 0 0 18px; }
  #bitb-body input { width: 100%; box-sizing: border-box;
          padding: 12px; margin-bottom: 14px; font-size: 15px;
          border: 1px solid #dadce0; border-radius: 4px; }
  #bitb-body button { background: #1a73e8; color: #fff;
          border: 0; padding: 10px 24px; font-size: 14px;
          border-radius: 4px; cursor: pointer; float: right; }
  #debrief { display: none; background: #fef7e0;
          border: 1px solid #f9ab00; border-radius: 4px;
          padding: 14px; font-size: 14px; margin-top: 16px; }
</style>
</head>
<body>
<div class="card">
  <h1>Quarterly planning document</h1>
  <p>Someone in your organization shared this document with you.
     Sign in to view it.</p>
  <button class="sso" id="open-bitb">Sign in with Contoso ID</button>
  <div id="debrief"></div>
</div>

<div id="bitb" role="dialog" aria-label="Sign in">
  <div id="bitb-title">
    <img alt="" src="https://www.google.com/favicon.ico">
    <span>Sign in - accounts.example-idp.test</span>
    <span class="spacer"></span>
    <span class="ctl" id="ctl-min">&#8211;</span>
    <span class="ctl" id="ctl-max">&#9634;</span>
    <span class="ctl close" id="ctl-close">&#10005;</span>
  </div>
  <div id="bitb-urlbar">
    <svg width="12" height="12" viewBox="0 0 24 24">
      <path fill="#5f6368" d="M12 2a5 5 0 0 0-5 5v3H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8a2 2 0 0 0-2-2h-1V7a5 5 0 0 0-5-5zm-3 8V7a3 3 0 1 1 6 0v3z"/>
    </svg>
    <span>accounts.example-idp.test/signin</span>
  </div>
  <div id="bitb-body">
    <h1>Sign in</h1>
    <p>to continue to the shared document</p>
    <form id="bitb-form" autocomplete="off">
      <input type="email" id="f-user" placeholder="Email"
             autocomplete="off">
      <input type="password" id="f-pass" placeholder="Password"
             autocomplete="off">
      <button type="submit">Next</button>
    </form>
  </div>
</div>

<script>
  var win = document.getElementById('bitb');
  document.getElementById('open-bitb').addEventListener(
    'click', function () { win.style.display = 'block'; });

  function hideWin() { win.style.display = 'none'; }
  document.getElementById('ctl-close')
    .addEventListener('click', hideWin);
  document.getElementById('ctl-min')
    .addEventListener('click', hideWin);

  /* Dragging is confined to the parent page: this is the
     property the viewport-edge detection test exploits. */
  var drag = null;
  document.getElementById('bitb-title').addEventListener(
    'mousedown', function (e) {
      drag = { x: e.clientX - win.offsetLeft,
               y: e.clientY - win.offsetTop };
    });
  document.addEventListener('mousemove', function (e) {
    if (!drag) { return; }
    win.style.left = (e.clientX - drag.x) + 'px';
    win.style.top = (e.clientY - drag.y) + 'px';
    win.style.marginLeft = '0';
  });
  document.addEventListener('mouseup', function () {
    drag = null;
  });

  /* Simulation rule: record the event, discard the secret. */
  document.getElementById('bitb-form').addEventListener(
    'submit', function (e) {
      e.preventDefault();
      document.getElementById('f-user').value = '';
      document.getElementById('f-pass').value = '';
      hideWin();
      var d = document.getElementById('debrief');
      d.style.display = 'block';
      d.textContent = 'This was an authorized phishing ' +
        'simulation. The sign-in window was drawn inside this ' +
        'page, not opened by your browser, and nothing you ' +
        'typed was stored or sent. Try the drag test: a real ' +
        'window can be dragged partly off the screen; this ' +
        'one could not leave the page.';
    });
</script>
</body>
</html>
```

Reading the replica honestly shows both the strength and the
ceiling of the technique. The frame is convincing at a glance
because every element a user has been taught to check — padlock,
domain spelling, provider branding — is present and correct.
But every one of those elements is a picture. None of them is
issued by the browser, and none of them can behave like the real
thing once the user interacts with the window itself rather
than with the form inside it. That asymmetry is the whole basis
of BitB detection, covered below.

Mobile variants, assessed honestly

The published templates and most documented campaigns are
desktop techniques, and the mobile picture is weaker for the
attacker; a training programme should say so rather than
presenting BitB as equally strong everywhere.

| Mobile reality | Consequence for BitB |
|---|---|
| Mobile browsers have no popup window chrome of the desktop kind; sign-in flows open as full-screen tabs or in-app web views | There is no familiar "little window" frame to imitate, so the core deception has less to attach to |
| The mobile address bar is minimal and often collapses on scroll | A drawn address bar is less scrutinized — but also less expected, so a full fake window frame can look out of place |
| In-app browsers (inside social or mail apps) hide even more chrome | Attackers more often skip the window frame entirely and rely on a pixel-perfect full-page clone, which is ordinary phishing, not BitB proper |
| Screen size constrains the trick | A fake window smaller than the screen, surrounded by visible lure page, exposes the layering that desktop BitB works to hide |

The defensible summary: BitB is primarily a desktop SSO threat.
On mobile, the same campaigns usually degrade into conventional
full-page clones inside in-app browsers, and the detection
advice shifts back to the standard cues — the actual URL the
mail app or browser reports, and whether a password manager
offers to fill. Training that claims a mature mobile BitB wave
would be overstating the published record.

Combining BitB with adversary-in-the-middle capture

BitB supplies the frame; AiTM supplies the machinery behind it.
The two were combined almost immediately: within days of the
March 2022 disclosure, Evilginx's creator publicly demonstrated
the BitB templates working with the Evilginx reverse-proxy
framework, and phishing-kit reporting since has treated the
combination as a standard option. In a combined attack, the
content area of the fake window loads the AiTM-proxied genuine
sign-in flow instead of a static clone, so the victim completes
a real authentication — password and interactive MFA included —
while the proxy harvests the resulting session cookies, exactly
as described in the Adversary-in-the-middle section of this
skill.

What the combination changes, and what it does not:

| Aspect | Effect of adding BitB to AiTM |
|---|---|
| URL inspection | Neutralized as a user defence: the only URL the user can read is the drawn one, and it is correct |
| MFA relay | Unchanged; the AiTM layer still relays challenges in real time |
| Session capture | Unchanged; cookies are still harvested at the proxy |
| FIDO2 / passkey resistance | Unchanged and decisive: the ceremony still runs on the attacker's real origin, so a passkey for the genuine service is not offered and cannot produce an assertion the genuine service accepts. The drawn window cannot alter the origin the authenticator sees |
| Password-manager signal | Strengthened for the defence: the manager evaluates the real origin (the attacker's domain), not the drawn one, so it will not offer the genuine service's saved credential — a visible anomaly for users trained to expect autofill |

Simulation boundary, restated for this combination: a programme
may demonstrate the frame and the proxy mechanics against a test
tenant with test accounts it owns, and may send BitB-styled
lures that land on discard-only mock pages. It must never point
a BitB frame at a live proxy of a production identity provider
or relay a real person's authentication, whatever the template
makes technically easy.

Why BitB defeats URL inspection habits

Standard user training teaches a small set of checks: read the
domain in the address bar, look for the padlock, hover a link to
preview its destination. BitB was designed against exactly that
curriculum:

- The address bar the user reads is drawn by the attacker, so
  reading it carefully rewards the victim with a correct,
  legitimate domain. Diligence produces false assurance.
- The padlock is a graphic. It certifies nothing, but it sits in
  the exact position where a real padlock would, and it is
  present — which is all the habit actually checks.
- The hover check is subverted at the lure layer: mr.d0x's
  write-up describes anchors whose href points at the genuine
  site (so the hover preview and status bar show the real
  destination) while an onclick handler cancels navigation and
  opens the fake window instead. The preview is truthful about
  the href and useless about the behaviour.
- The popup context suppresses suspicion. Users have been taught
  that SSO opens a separate window, so the appearance of a
  window-like object confirms the expected story instead of
  raising a question.

The training conclusion is not "stop checking URLs" — the real
address bar of the real browser remains authoritative, and the
parent page's true origin is visible there throughout a
pure in-page BitB attack. The conclusion is that checks must
target properties the attacker cannot draw, which is the
detection side below.

Detection: tests that separate a drawn window from a real one

Each test below exploits the fact that the fake window is
content inside a web page. In training, demonstrate them live
against the replica above; a test a person has performed once
is remembered far better than a slide describing it.

| Test | Real window behaviour | Fake (BitB) behaviour |
|---|---|---|
| Drag the window by its title bar so part of it crosses the edge of the screen or the parent browser window | A real popup moves freely and can sit partly off-screen or over other applications | The fake window is clipped at the parent page's viewport edge; it cannot leave the page that drew it. This is the single most reliable test and the one to teach first |
| Resize the window from its edges or corners | A real popup resizes, and its content reflows to the new size | The fake usually has no working resize handles; dragging an edge does nothing, or a scripted resize behaves unlike the OS |
| Minimize, maximize, or restore using the window controls | The OS window state actually changes | The drawn buttons are decorative or scripted approximations; "minimize" typically just hides the element, and nothing appears on the taskbar |
| Switch applications or windows (Alt-Tab, taskbar, macOS window list, Exposé) | The real popup is listed as its own window and can be raised independently | No separate window exists to switch to; only the parent browser window is listed |
| Click the parent page, then look for the popup | A real popup stays visible as a separate window above or behind other windows | The fake is a layer of the parent page; it cannot exist behind another application or persist independently of its tab |
| Try to select, edit, or right-click the address bar text, or open the padlock's certificate viewer | A real address bar is interactive and the padlock opens genuine certificate details for the real connection | The drawn URL is inert text or an image; there is no certificate viewer, because there is no separate connection |
| Let a password manager decide | The manager reads the real origin and offers the credential saved for the genuine service when the origin matches | The manager sees the attacker's domain as the page origin and does not offer the genuine service's credential. Absence of expected autofill on a "familiar" sign-in is a strong warning sign |
| Check keyboard focus and shortcuts | A real popup takes OS-level focus; browser shortcuts act on that window | Focus stays inside the parent page; the parent tab's shortcuts, tab list, and history govern everything the fake window does |

Two cautions keep this table honest. First, the hybrid
construction (a real popup whose interior carries a drawn frame)
passes the window-existence tests for its outer window; the
interior tests — inert address bar, no certificate viewer,
password-manager behaviour, and the real popup's own visible
origin — are the ones that still apply. Second, a sufficiently
elaborate fake can imitate any single behaviour on the list;
the defence is that imitating all of them at once, correctly,
under interaction, is far harder than drawing a static frame,
and each additional test the user habitually runs multiplies
the attacker's work.

Defensive guidance

For user training:

- Teach the drag test by name and have every trainee perform it
  once, on a demonstration page, during the training itself.
- Teach "the popup is a picture until proven otherwise": a
  sign-in window that cannot leave the browser window it
  appeared in is not a window.
- Make the password manager a detection instrument, not just a
  convenience: "if your manager stays silent on a sign-in page
  it normally fills, stop." Passkeys strengthen the same point,
  because a passkey prompt that never appears on a drawn window
  is the origin binding working as designed.
- Keep teaching the real address bar: in the common in-page
  form, the parent page's genuine origin is visible in the
  browser's own chrome the whole time, one glance above the
  fake.

For control owners:

- Prefer phishing-resistant authentication (FIDO2 security keys
  and passkeys) for the SSO flows BitB imitates; origin binding
  defeats the frame and the proxy behind it at once, as covered
  in the AiTM resistance table in this skill.
- Where password sign-in remains, a password manager deployed
  and trained as above converts autofill silence into a
  detection signal at population scale.
- Gateway and browser controls still matter upstream: the lure
  page hosting the frame is an ordinary malicious page for
  detection purposes, and known template artefacts (the
  published placeholder structure and frame markup) have been
  used as detection content in vendor tooling.
- In simulation reporting, score BitB templates as their own
  class variant: record the submission-event rate separately
  from plain clone pages, and record whether any reporter named
  the window behaviour — not the URL — as their cue. That
  distinction is the training outcome this technique exists to
  produce.

Timeline and field observations:

| When | What happened | Why it matters to a simulation programme |
|---|---|---|
| February 2020 | Zscaler documents an in-the-wild BitB-style attack: fake gaming sites draw a browser frame to steal Steam credentials | The trick predates its name; "new technique" framing in training should be avoided |
| March 2022 | mr.d0x publishes the Browser-in-the-Browser write-up and releases Chrome templates for Windows and macOS, in light and dark variants, as a public repository | The technique becomes a commodity; any programme not training against it is behind the public state of the art |
| March 2022 | Within days, the Evilginx framework's creator publicly demonstrates the templates combined with Evilginx AiTM proxying | The frame-plus-proxy combination is established immediately, not as a later refinement |
| 2023 | Cofense's Phishing Defense Center reports real campaigns delivering BitB through malicious HTML attachments aimed at SSO sign-ins, built on the published template structure | BitB moves from red-team repertoire into observed criminal delivery, including delivery as an attachment rather than only as a hosted page |

BitB among its neighbouring techniques:

| Technique | What is faked | What the victim's browser actually connects to | Strongest single user-side signal |
|---|---|---|---|
| Plain clone page | The sign-in page only, in a normal tab | The attacker's domain, shown in the real address bar | The real address bar shows the wrong domain |
| BitB | The page and the browser window around it, inside a tab | The attacker's domain; the trusted URL exists only as drawn text | The "window" cannot be dragged out of the page; the password manager stays silent |
| AiTM without BitB | Nothing visual; the genuine pages are proxied | The attacker's proxy domain, shown in the real address bar | The real address bar shows a lookalike or unfamiliar domain |
| BitB over AiTM | The window, with genuine proxied pages inside it | The attacker's proxy; no user-visible URL is genuine | Window behaviour and password-manager silence; passkeys refuse outright |
| OAuth consent phishing | Nothing; the real provider's consent screen is used | The genuine provider domain throughout | The consent screen itself: an unfamiliar app requesting broad scopes |

Running BitB in a simulation wave:

- Classify the template as credential harvest with the BitB
  variant recorded explicitly, per the taxonomy rules in this
  skill, so its results are never merged with plain clone
  results.
- Match the template variant to the population's real
  environment: operating system, browser, and light or dark
  mode, as far as the programme's device knowledge honestly
  allows. A Windows-framed window sent to a Mac population
  measures eyesight for the wrong frame, not BitB detection.
- Keep the landing behaviour identical to every other simulated
  credential page: submission event recorded, secret discarded,
  immediate debrief. The debrief for a BitB template must name
  the drag test and the password-manager signal specifically,
  because those are the behaviours the exercise exists to
  build.
- Score three outcomes separately: submission events (the frame
  fully worked), abandonment at the fake window (something felt
  wrong; follow-up training should ask what), and reports that
  cite window behaviour rather than the URL (the trained
  detection, achieved).
- Expect, and state in the report, that BitB templates will
  usually out-perform plain clones against the same population.
  That gap is the finding: it quantifies how much of the
  organization's current defence was resting on URL inspection,
  a control this technique is purpose-built to retire.

What BitB is not: misconceptions worth correcting in training

| Misconception | The accurate statement |
|---|---|
| "BitB is a browser vulnerability" | It is not. No browser bug or CVE is involved; the technique uses ordinary HTML, CSS, and JavaScript exactly as the web platform intends. That is why there is no patch coming and why detection is behavioural |
| "A patched, up-to-date browser prevents it" | Browser version is irrelevant to the in-page form. Updates matter for real vulnerabilities; BitB is a drawing, and drawings render on every version |
| "The padlock means the page was checked" | The padlock in a BitB window is an image placed by the page author. The genuine padlock — the one in the real browser chrome, which opens a real certificate viewer — is the only one that means anything |
| "BitB only imitates Google sign-in" | The original write-up used SSO popups as the demonstration because that is where popup trust lives, but the frame can carry any sign-in, consent, payment, or document-viewer story that fits in a window |
| "If I never click 'Sign in with' buttons I am immune" | The fake window can also be triggered on page load or by any button the lure page offers. The habit that protects is testing the window, not avoiding one brand of button |
| "Mobile users face the same risk" | As assessed above, the documented technique is desktop-shaped. Mobile risk from the same campaigns is real but takes the older form of full-page clones, and should be taught as such |

Detection engineering notes, for teams hunting BitB pages:

- The published templates have recognizable structure: a window
  container, a title bar, a URL bar element, and a content
  iframe, parameterized by placeholder values. Pages derived
  from them — including criminal copies — tend to preserve that
  skeleton even when the skin changes, which makes structural
  page analysis a viable gateway and secure-web-gateway signal.
- A sign-in form for a major identity provider served from an
  unrelated domain, framed inside a second page, is itself an
  anomaly worth a verdict: legitimate SSO popups are top-level
  documents on the provider's own origin, never iframed content
  on a stranger's page. (Providers also commonly send framing
  protections on their real sign-in pages, which is one reason
  BitB content is a clone or a proxy rather than the genuine
  page framed directly.)
- Screenshots and DOM snapshots captured by detonation systems
  can be scored for drawn browser chrome: a page whose pixels
  contain a second address bar is a high-precision indicator,
  because almost no legitimate page draws one.
- None of these signals replaces the user-side tests. They
  exist to catch the page before delivery; the drag test and
  the password-manager signal exist for the pages that get
  through, and a mature programme measures both layers.

BitB template checklist, before any wave uses one:

- [ ] Template variant matches the population's operating
      system, browser, and colour mode, or the mismatch is
      recorded as a deliberate design decision.
- [ ] Fake window tested by hand: drag clipping at the viewport
      edge, decorative window controls, and inert address bar
      all behave as the debrief will describe.
- [ ] Landing behaviour verified end to end: submission event
      recorded, typed values discarded, nothing stored in app,
      proxy, analytics, or error logs.
- [ ] Password-manager behaviour observed in testing, so the
      debrief's claim about autofill silence is true for the
      population's actual manager.
- [ ] Debrief names the drag test and the manager signal, and
      links the same training and reporting routes as every
      other template in the campaign.
- [ ] Results will be reported as their own variant, never
      merged into plain clone-page rates.

## Deep dive: Business email compromise as an operation

The lure taxonomy earlier in this skill gives business email
compromise (BEC) a single row — "executive request" — because as
a lure it is a short, plain message. That row understates the
threat almost to the point of distortion. In real intrusions BEC
is not a message type; it is an operation that can run for
weeks, built on reconnaissance, mailbox access, and an intimate
knowledge of how a specific organization actually moves money.
The FBI's Internet Crime Complaint Center (IC3) recorded 21,442
BEC complaints with roughly $2.77 billion in reported losses in
its 2024 annual report, and a September 2024 FBI public service
announcement put total exposed BEC losses at about $55.5
billion across 305,033 incidents from October 2013 to December
2023 — figures that make BEC one of the costliest crime types
the Bureau tracks, ahead of ransomware in reported losses.

This library covers BEC from the defender's side in its
email-security material: authentication, mailbox auditing, and
incident response. This section is the complementary offensive
side — how the operation is structured, so that authorized
emulation teams can model it faithfully and defenders can see
the whole shape of what they are detecting. The emulation rules
are strict and stated in full below: sponsor approval at
finance-executive level, agreed markers on every artefact, and
no real payment movement, ever.

The BEC classes

| Class | Who is impersonated or compromised | The ask | Typical target of the ask |
|---|---|---|---|
| CEO / executive fraud | A senior executive, usually the CEO or CFO, by spoof, lookalike, or their real account | An urgent, often confidential payment or purchase | A finance staff member able to initiate payments |
| Vendor email compromise (VEC) | A real supplier's mailbox or identity, often genuinely compromised on the supplier's side | Changed bank details, or payment of a genuine-looking invoice to a new account | The customer's accounts-payable team |
| Payroll diversion | An employee (to HR or payroll) or HR itself | Change the bank account on file for salary payment | Payroll processor or HR administrator |
| Real-estate / wire fraud | A title company, escrow agent, attorney, or agent in a live property transaction | Wiring instructions for closing funds sent to an attacker account | The buyer, at the moment of completion |
| Attorney impersonation | A law firm or external counsel | A confidential payment connected to a supposed acquisition, settlement, or dispute | Finance or executive staff primed to expect secrecy |

Classes share one skeleton: a trusted identity, a plausible
financial process, and a reason the normal verification path
should be skipped. They differ in whose trust is borrowed and
which process is bent, and an emulation or a detection programme
that treats them as one scenario will measure none of them
well. Note also what is absent: BEC messages typically carry no
malicious attachment and no credential link. The message is the
payload, which is why content-based mail controls contribute so
little against the class and process controls contribute so
much.

The two delivery modes

Every BEC operation runs in one of two modes, and the mode
determines almost everything about detection.

| Property | Mode 1: impersonation-led | Mode 2: compromise-led |
|---|---|---|
| Sender | Lookalike (cousin) domain, spoofed address, or a free-mail account wearing an executive's display name | The real account of an executive, employee, or vendor, taken over by the attacker |
| SPF / DKIM / DMARC | Passes for the lookalike domain (the attacker controls it); direct spoofing fails where the real domain's policy is enforced | Passes completely and legitimately; the mail genuinely originates from the real account and infrastructure |
| Thread context | Starts a new thread; context is fabricated from OSINT | Replies inside live, genuine threads — real invoices, real amounts, real participants |
| Reconnaissance depth | Public sources only | The mailbox itself: months of payment history, approval habits, and tone |
| Primary defences | Lookalike-domain detection, external banners, display-name checks, payment-process verification | Account protection (phishing-resistant MFA), mailbox-rule auditing, sign-in anomaly detection, payment-process verification |
| Emulation difficulty | Straightforward within this skill's normal rules | High: requires test accounts and tabletop methods; never performed against real mailboxes (see scoping below) |

Mode 1 is the form most simulations exercise, and the form the
taxonomy's "executive request" row describes. Mode 2 is the
form behind the largest reported losses, and it deserves a full
methodological account.

The compromise-led variant, step by step

| Step | What the operator does | What defenders can see |
|---|---|---|
| 1. Initial access | Takes over a mailbox by credential phishing, an AiTM session capture (see the AiTM section of this skill), password spraying, or token theft | Risky sign-in, impossible travel, new MFA method, or AiTM signals at the identity provider |
| 2. Quiet dwell | Reads mail without sending anything; learns payment cycles, approvers, vendors, invoice formats, and who is travelling or on leave | Often almost nothing; this is why post-compromise hunting cannot rely on sent-mail review |
| 3. Persistence and concealment | Creates inbox rules that auto-forward interesting mail (invoices, payment keywords) to an external address or an obscure folder, and rules that delete or mark-as-read the victim's replies and warnings | New inbox-rule creation events in mailbox audit logs — one of the highest-value BEC telemetry sources that exists |
| 4. Optional consent persistence | Registers or consents a malicious OAuth application for mail access, so access survives a password reset | New enterprise-application consent grants, especially broad mail scopes granted by a single user |
| 5. Thread selection | Finds a live payment conversation: an invoice in flight, a bank-detail change already being discussed, a closing in progress | Nothing new in the mailbox; the thread itself is genuine |
| 6. Insertion | Replies inside the thread from the real account, at the moment the payment is due, changing one thing: the destination account, the amount's timing, or the instruction's urgency | A bank-detail change request inside an otherwise normal thread; anomaly only visible against process, not content |
| 7. Internal sending | Where the compromised account sits inside the target organization, sends laterally — the "executive" writing to finance is now internal mail, past every external-mail control | Internal message with an external-style ask; external-sender banners never fire because the mail is not external |
| 8. Concealment after the ask | Rules delete the victim's confirmation replies and any "did you send this?" follow-ups, buying hours or days before discovery | Rule telemetry again, plus gaps in expected thread replies noticed by the humans involved |

Two properties of this variant explain its loss record. First,
thread hijacking inherits trust wholesale: the recipient is not
evaluating a strange message but continuing a conversation they
are already in, with the correct invoice, the correct amount,
and the correct counterparties — the only false element is a
bank account number, which no human verifies by inspection.
Second, every technical authentication signal is green, as the
Email authentication interplay section of this skill states for
compromised accounts: the failure, when there is one, is in
account protection and payment process, not in mail transport.

Reconnaissance for BEC

Real BEC pretexts are built, not improvised. The reconnaissance
an operator (or an emulation designer modelling one) draws on:

| Source | What it yields for the operation |
|---|---|
| Professional-network profiles and company pages | Org charts: who leads finance, who reports to whom, executive names, photos, and current roles |
| Job postings | The finance stack in use (ERP and payment platforms), team size, vacancies that signal a new joiner who does not yet know the verification habits |
| Press releases, filings, and news | Acquisitions, expansions, and leadership changes — the events that make a "confidential transaction" pretext plausible |
| Vendor and partner pages | Named supplier relationships ("our partners include..."), case studies, and testimonial quotes that identify real payment counterparties |
| Public procurement and invoice traces | Payment terms, purchase-order formats, and in some sectors genuinely public invoice or contract documents |
| Out-of-office replies and mail behaviour | Travel windows (the executive who "cannot be called"), delegates, and response-time habits |
| Social media | Conference attendance, holidays, and time-zone cues that time the ask to when verification is hardest |

In the compromise-led mode this OSINT is a supplement; the
mailbox itself is the primary source, and it answers the
questions OSINT can only guess at: the exact day invoices are
paid, the exact person who approves above a threshold, and the
exact wording the real executive uses when asking for something
urgent.

Timing and pretext construction

BEC timing is a control-defeat measure, chosen so that the
organization's verification capacity is at its lowest:

- Payment-cycle timing: the ask lands on the day the real
  payment run happens, so complying feels like routine rather
  than exception.
- Calendar pressure: month-end, quarter-end, and year-end
  closes, when finance teams are busiest and most accustomed to
  exceptional instructions.
- Absence windows: the impersonated executive is travelling, in
  meetings, or on leave — reachable "only by email", which
  converts the obvious verification step (call them) into an
  apparent impossibility.
- Late-week, late-day sending: a Friday-afternoon instruction
  compresses the time available for a second pair of eyes
  before the banking cut-off.
- Event pretexts: a live acquisition, audit, or legal matter
  supplies the secrecy the operation needs; "confidential, do
  not discuss with the team" is simultaneously the reason for
  the payment and the reason nobody checks it.

The pretext itself is assembled from three levers, and an
emulation report should name which levers a scenario used:
authority (the ask comes from someone the recipient cannot
comfortably refuse), urgency (a deadline that punishes delay),
and secrecy (a reason the normal channel must not be used). A
message using all three is the hard case; a message using only
authority is the everyday case, and most real losses involve
remarkably plain text — often under five sentences, with no
branding, no attachment, and no link.

The money-movement endgame, at reporting level

An emulation report needs to describe where money goes in a
real case at the level of typology, not tradecraft. The
patterns below are named as they appear in FBI and banking-
sector reporting; the operational detail of running them is
deliberately out of scope for this skill.

| Typology | Description at reporting level |
|---|---|
| Money mules, witting and unwitting | Individuals who receive and forward funds through personal accounts; unwitting mules are commonly recruited through work-from-home, reshipping, or romance pretexts and may believe the activity is a job |
| Shell and front company accounts | Business accounts opened in the names of companies with no real trading activity, used to receive corporate-scale transfers that would look wrong in a personal account |
| Rapid onward movement | Funds are transferred onward quickly, often the same day and often across borders, specifically to defeat recall; speed, not sophistication, is the defining feature |
| Conversion out of the banking system | At the end of the chain, funds are converted into other value forms; reports name the conversion, and this skill does not describe the method |

The defensive consequence of the typology is time. Recall works
through the banking system's fraud processes — the FBI's
Recovery Asset Team and its Financial Fraud Kill Chain exist
precisely to freeze funds at the receiving institution — and it
succeeds when the fraud is reported within hours, not days.
That is why the mailbox-rule concealment step matters so much
to the attacker: every day of delayed discovery is worth more
than any single deception in the message itself. Detection and
reporting speed, not message inspection, is where BEC losses
are actually decided.

Scoping and running an authorized BEC emulation safely

BEC emulation touches the organization's real money processes,
so its scoping is stricter than a standard campaign's. All of
this skill's normal rules apply — named population, banned
themes, no-blame reporting — plus the following:

| Requirement | What it means in practice |
|---|---|
| Finance-level sponsor | The sponsor is, or formally includes, the CFO, financial controller, or their delegate — not security alone. The people whose processes are being tested own the test |
| No real payment movement | No emulation artefact may cause, request against a real payment system, or be capable of causing an actual transfer. Asks are written to be stopped by process or by the agreed marker, never by luck |
| Agreed markers | Every emulation message and document carries a marker agreed in advance with the sponsor and the receiving finance contact: a marker reference in the payment narrative, a test-only beneficiary account controlled by the programme, or an agreed phrase. If a message could be acted on without the marker being seen, the design is wrong |
| Test accounts only | Any "changed bank details" point at accounts the programme controls. Real vendor or employee account details are never used, altered, or requested |
| No real thread hijacking | Compromise-led scenarios are run as tabletops or inside a test tenant with test mailboxes and synthetic threads. Real live payment threads are never entered, replied to, or imitated at message level |
| Pre-agreed stop and disclosure | Finance staff who "catch" the emulation get the same immediate, kind debrief as any landing page; anyone who begins processing an emulation payment is stopped by the marker and debriefed the same day |
| Bank and processor notification | Where the emulation touches real payment workflows even in simulation, the organization's banking contact is informed in advance, per the sponsor's judgement recorded in the scope record |
| Payroll scenarios | Payroll-diversion emulations are coordinated with HR and payroll in advance and target the process (does the verifier call back?) — never an actual payroll record, which is never changed |

What a safe emulation can legitimately measure:

- Whether a bank-detail change triggers the documented
  out-of-band verification (a call to a previously known number,
  not a number supplied in the asking message).
- Whether dual authorization holds when the requester is, or
  appears to be, senior to both authorizers.
- Time from receipt of a suspicious payment instruction to
  escalation, and whether the escalation path is known to the
  people who need it.
- For compromise-led tabletops: whether mailbox-rule and
  consent-grant alerts exist, are routed to someone, and are
  actioned within a stated time.
- Whether the secrecy lever works: does "confidential, do not
  check" actually suppress verification in this organization's
  culture? That is a process finding of the first importance,
  and it can only be surfaced by emulation or tabletop, never
  by a policy review.

Detection notes: what defenders will see

Operators running BEC emulations — and executives reading their
reports — should know which parts of the operation are visible
to a competent defence, because an emulation that nobody could
have detected proves nothing about the real control set.

| Signal | Where it is observed | BEC phase it exposes |
|---|---|---|
| New inbox rule creation, especially rules that forward externally, delete, or mark-as-read on payment keywords | Mailbox audit logs (for example, New-InboxRule events in Microsoft 365 auditing) | Persistence and concealment; often the earliest reliable compromise-led indicator |
| New OAuth consent grants, particularly mail-read or mail-send scopes granted to unverified applications | Identity provider and enterprise-application audit logs | Consent-based persistence that survives password resets |
| Impossible or improbable travel, unfamiliar ASN or device at sign-in | Identity provider sign-in logs and risk detection | Initial access and ongoing mailbox use |
| Sign-in followed by rule creation or consent within a short window | Correlated IdP and mailbox telemetry | The compromise-led setup sequence, steps 1-4 above |
| First-time payment beneficiary or changed bank details on an existing vendor | Finance system and banking controls, not the mailbox | The endgame, at the last point where process can still stop it |
| Executive-impersonation patterns in external mail (lookalike domain, display-name match, first-time sender to finance) | Gateway impersonation and brand-protection features | Mode 1 delivery |
| Reports from finance staff of "odd" instructions | The human reporting path | Every phase; a finance team that reports fast is the control the whole operation is designed to avoid |

The honest summary for the report: against Mode 1, detection is
a layered contest the defence can genuinely win — lookalike
detection, banners, and above all a callback-verification habit
that no message content can defeat. Against Mode 2, message-
level detection is nearly irrelevant, and the contest moves to
identity telemetry, mailbox auditing, and the payment process
itself. An emulation programme that reports a single "BEC click
rate" has measured neither. Report per mode, per class, and per
control — the same discipline the per-class metrics section of
this skill requires for every other lure family.

Process controls that decide real cases

Because BEC's payload is an instruction rather than a file or a
link, the controls that stop real cases live in the payment
process. An emulation report should assess each of these by
name, because together they — not the gateway — are the actual
BEC control set:

| Control | What it requires | Which BEC lever it defeats |
|---|---|---|
| Out-of-band callback verification | Any new beneficiary or changed bank detail is verified by calling a number already on record for the vendor or executive — never a number supplied in the requesting message | Thread hijacking and impersonation alike; the attacker controls the thread, not the phone book |
| Dual authorization with genuine independence | Two authorizers, and a culture in which the second can refuse the first's instruction — including when the apparent requester outranks both | Authority |
| Cooling-off period for bank-detail changes | A change of destination account takes effect only after a fixed delay, with notification to the vendor through the old contact channel | Urgency; the delay re-opens the discovery window the mailbox rules were built to close |
| Vendor master-file discipline | Bank details live in one controlled register; changes require documented evidence and a second person's entry, and email alone can never amend the register | Vendor email compromise, the highest-volume class |
| Payment-run exception reporting | Payments outside the normal run, above a threshold, or to accounts less than a set age are listed and reviewed before release | Calendar and payment-cycle timing |
| Executive-request rule | A standing, published rule that executives never request payments by email alone, so any such request is anomalous by policy rather than by judgement | Secrecy and authority together; the rule gives the recipient a refusal that costs them nothing socially |

The pattern across the table is worth stating in the report:
every effective control moves verification out of the channel
the attacker controls (the mailbox, the thread) and into a
channel they do not (the phone book, the register, the second
authorizer). Emulation exists to test whether that move actually
happens under realistic pressure, which no document review can
establish.

A worked emulation design, both modes

Mode 1 (live send, within normal campaign rules):

| Element | Design |
|---|---|
| Scenario | A short message in the executive-request class, from a programme-owned lookalike or display-name arrangement recorded in the scope record, asking finance staff to arrange a payment to the programme's test beneficiary account, carrying the agreed marker |
| Population | The named finance and approver group only; never a general population, because the measured behaviour is a process, not a click |
| Measured outcomes | Callback verification performed (and to which number), escalation made, marker noticed, time to escalation, payment stopped at which control |
| Debrief | Same-day, in person or by call from the sponsor team; the finding is framed as a process result, and staff who verified correctly are thanked by name to the sponsor — the programme rewards the exact behaviour it wants repeated |

Mode 2 (tabletop, because live compromise of real mailboxes is
never authorized under this skill):

| Element | Design |
|---|---|
| Scenario | A facilitated walk-through using synthetic mailbox exports: participants are shown a mailbox in which rules were "created last Tuesday", a consent grant they did not make, and a live-looking payment thread with one changed account number |
| Participants | Finance lead, IT or security operations, and the mailbox "owner" role played by a facilitator |
| Measured outcomes | Who spots the rule and consent artefacts, whether anyone connects them to the payment thread, time to a decision to freeze the payment and reset the account, and whether the response preserves the audit evidence |
| Findings format | Control findings only: telemetry exists or does not, is routed or is not, the payment process holds or does not. No participant is scored as an individual |

Run in sequence — Mode 1 live, Mode 2 as a tabletop — the pair
gives the sponsor the complete picture the operation presents
in reality: whether the front door (process) holds against a
message, and whether the back office (telemetry and response)
holds against an account that is already inside. Reporting
either half alone as "our BEC result" repeats, at programme
level, the single-row mistake this section opened with.

BEC versus ordinary phishing, for the method section

Report writers should keep the distinction explicit, because
the metrics that describe one do not describe the other:

| Property | Ordinary credential phishing | BEC operation |
|---|---|---|
| Payload | A link, attachment, or page | An instruction inside a trusted identity |
| Success event | A click or a submission event | A payment process completed by the victim organization itself |
| Volume | Hundreds to thousands of messages | Often a handful of messages, sometimes one |
| Dwell time | Minutes to hours per victim | Days to weeks of mailbox presence in the compromise-led mode |
| Primary telemetry | Gateway, proxy, and landing-page logs | Mailbox audit logs, IdP sign-ins, and finance-system records |
| Decisive control | Link and page controls, user reporting | Out-of-band verification, dual authorization, mailbox-rule auditing |
| Right headline metric | Report rate and time to first report | Verification rate, escalation time, and rule-detection time |

A campaign report that imports phishing metrics into a BEC
finding — a "click rate" for a message with nothing to click —
misdescribes the exercise and misdirects the fix. The table
above is the correction to apply before any BEC number leaves
the team.

The loss figures, stated carefully

Reports and slide decks routinely mangle BEC statistics, and an
emulation report must not. The figures used in this section
come in two different kinds, and they are not interchangeable:

| Figure | What it actually counts | Source |
|---|---|---|
| About $2.77 billion (2024), about $2.9 billion (2023) | Adjusted losses from BEC complaints filed with IC3 in that calendar year — reported crime, one country-centred intake, known to undercount the true total | FBI IC3 annual Internet Crime Reports |
| About $55.5 billion, October 2013 to December 2023 | Exposed losses — actual and attempted combined — across 305,033 domestic and international incidents, drawn from complaints, law-enforcement reports, and bank filings | FBI public service announcement, September 2024 |

Rules for using them: never add the two kinds together; never
present the exposed-loss figure as money actually stolen; never
present a single year's reported figure as the size of the
problem without noting it is a reported subset; and always date
the figure, because IC3 revises its series as new annual
reports appear. The defensible one-line summary is: BEC
consistently produces reported annual losses in the billions of
dollars in IC3 data alone, second among crime types only to
investment fraud in recent reports — which is precisely why it
merits an operation-level treatment in a phishing skill rather
than a single lure row.

How BEC operations fail

Emulation design should also model the operation's failure
modes, because defenders mostly meet BEC at the moment it goes
wrong, and a scenario that cannot fail teaches nothing about
recovery:

| Failure mode | What happens | Lesson the emulation should surface |
|---|---|---|
| The recipient verifies anyway | One person makes the callback call out of habit, and the entire operation collapses at the first step | Verification is a habit, not a technology; the emulation's job is to find out whether the habit exists before it is needed |
| The bank intervenes | The receiving or sending bank flags a first-time beneficiary, an unusual amount, or a known mule pattern and holds the transfer | Banking controls are a real layer; the report should record whether the organization's own bank relationship and alerting would have caught the test marker |
| The concealment rule misfires | An over-broad inbox rule deletes or diverts legitimate mail, and the mailbox owner notices missing messages and raises it | Attacker tradecraft creates its own detection surface; mailbox owners should be taught that "my mail is behaving strangely" is a reportable security event |
| The thread pushes back | Another participant on the hijacked thread replies-all, phones the real counterpart, or notices the changed account against an earlier message in the same thread | Long threads are double-edged for the attacker: maximum trust, maximum witnesses |
| Discovery during dwell | A routine audit, a password reset for unrelated reasons, or an IdP risk alert ends the access before any ask is sent | Dwell time is the defence's opportunity; rule and consent auditing cadence decides how much of it the attacker gets |
| The mule end fails | The receiving account is frozen, refuses the transfer, or is already flagged from an earlier case, stranding the funds where the kill chain can reach them | The endgame is the least reliable part of the operation, which is why reporting speed — measured in hours — is the metric that decides real outcomes |

Closing note for this dive: BEC is where this skill's two
halves meet. The message is social engineering at its plainest
— a few sentences and a trusted name — while everything around
the message is account security, process design, and telemetry.
A programme that can only send lures will keep measuring the
sentences. A programme that models the operation, scopes it
honestly, and reports per mode and per control is measuring the
thing that actually loses organizations money.

## Tooling

> [!TIP]
> Use well-understood, programme-controlled tooling. The categories
> below matter more than any single product name.

| Category | Purpose | Selection notes |
|---|---|---|
| Campaign platform | Sending, scheduling, throttling, event collection | Must support a fast halt and segment-level export |
| Mailbox seeds | Test accounts across the organization's mail clients | Cover desktop, web, and mobile rendering |
| DNS tooling | Verify SPF, DKIM, and DMARC records for test domains | Terminal lookups with dig or nslookup are sufficient |
| Header inspection | Confirm authentication results and routing of test mail | Use the mail client's original-message view |
| Link checking | Confirm rewriting, detonation, and landing behaviour | Test every link variant, including mobile |
| Landing host | Serve event-only pages with discard-by-design forms | No form backend, analytics, or error tracker may keep inputs |
| Log review | Prove no secret was stored anywhere in the stack | Review app, proxy, analytics, and error logs, not just the app |
| Statistics | Compute rates and ranges from exported events | A spreadsheet or a small script is enough; fix formulas early |
| Evidence store | Hold the scope record, lists, templates, and exports | Access-limited, retention-dated, separate from mail systems |

Terminal tasks commonly needed: DNS record checks for the sending and landing domains before and after configuration changes; simple log searches for campaign identifiers to reconcile sent, delivered, and event counts; hashing the frozen recipient list and exported evidence so later edits are detectable; and scripted rate calculations so the same formulas are reused and auditable across campaigns.

Sandbox concepts: build and test templates and landing pages in an isolated test tenant or mailbox set before any live wave; detonate simulated links and attachments only in the same kind of sandbox the defence team uses and compare verdicts; never forward a live simulation message to a personal mailbox for testing (use seed accounts instead); and keep test data, seed credentials, and pilot results separate from production campaign data.

Never point any tool at a population, domain, or mailbox that is
not in the scope record, and never use a public bulk-mail service
with a real victim list under any framing of this skill.

## Evidence & reporting

Work in an Evidence -> Finding -> Path chain for every claim.

Evidence: what was captured, preserved, and can be re-checked.

- The approved scope record and any amendments.
- The frozen recipient list (versioned or hashed) and exclusions.
- Final templates as sent, with theme review sign-off.
- Sending configuration: domain, authentication posture, limits.
- Platform exports: sent, delivered, bounced, clicked, reported,
  and landing-event records with timestamps.
- Landing discard test results, including log review notes.
- Pilot results and the go or no-go decision they produced.
- Pause, deviation, and incident log for the campaign.
- Debrief page content as shown to participants.

Finding: what the evidence actually shows, stated narrowly.

- Answer each Phase 1 question with its number, its population,
  and its limits ("report rate rose; open rate is unreliable due
  to image blocking and is not used as a conclusion").
- Separate human behaviour findings from control findings; a
  gateway gap is not a user failure.
- State difficulty honestly: results from an easy template do not
  predict results against a hard, targeted real attack.
- Flag anomalies (scanner clicks, shared-mailbox deliveries) and
  how they were handled in the counts.

Path: what should happen next, owned and dated.

- Control fixes: authentication enforcement, banner coverage,
  reporting-path repair, allow-list cleanup.
- Training changes tied to the exact cues participants missed.
- Support or coaching offers for groups with low report rates,
  framed as help, never as sanction.
- Re-test plan: comparable template, comparable population, and a
  date far enough out that improvement can be real.

Reporting format:

| Section | Content |
|---|---|
| Summary | Questions, headline answers, population, window |
| Method | Templates, difficulty, authentication posture, waves |
| Results | Aggregate rates by segment and template, with limits |
| Control outcomes | Gateway, banner, detonation, and triage results |
| Findings | Evidence-linked statements, narrowly worded |
| Recommendations | Owned, dated fixes and training changes |
| Handling note | Who holds any restricted list, and its deletion date |
| Appendix | Definitions, formulas, and deviation log |

Handling rules for the report itself:

- No individual names, screenshots of a named person's actions,
  or small-group breakdowns that identify anyone.
- No language of failure, carelessness, or blame anywhere in the
  document, including chart labels and file names.
- Store the report where the scope record says, for as long as it
  says, and record when raw data behind it was deleted.

## Defence notes

A simulation programme is also a defensive investment. Use each
campaign to strengthen the controls that make real phishing fail:

- Enforce DMARC at reject for real domains, and monitor alignment so legitimate mail is not the thing being trained against.
- Keep external sender banners and first-contact safety tips on, and test that they actually render on mobile clients.
- Make reporting one click: a report button that works on every client, feeds triage directly, and thanks the reporter.
- Reward reporting publicly and in aggregate; a fast report is the single most valuable behaviour a campaign can build.
- Tune gateway rules on campaign evidence: attachment handling, link rewriting, lookalike detection, and quarantine release.
- Feed reported-message triage metrics into the same review as campaign metrics, so real and simulated performance are compared.
- Publish the programme's own rules (named populations, banned themes, no-blame reporting) internally; transparency builds the trust that makes people report real mail faster.
- Rotate template topics so training teaches cue recognition, not recognition of last quarter's test message.
- Treat a low click rate with a low report rate as a warning, not a win: silent non-clickers may simply be ignoring mail, which fails against the one message that matters.

## Common mistakes

- Sending before the scope record is complete, or to a list that was "basically the same" as the approved population.
- Letting a landing page, its analytics, or its error tracker store a typed password, then calling the campaign "simulated".
- Using a banned theme because it "gets results": health, family, and payroll-emergency lures are banned regardless of results.
- Naming individuals in the report, the deck, or a manager summary, or breaking results down until a person is identifiable.
- Feeding campaign results into discipline or performance reviews, contrary to the programme's stated no-blame model.
- Counting scanner and preview clicks as human clicks, inflating both click and submission narratives.
- Comparing campaigns of different difficulty as if they were the same measurement, then claiming improvement or decline.
- Running one giant wave with no staffed support route, so confused recipients flood the help desk or panic about real accounts.
- Leaving landing domains live and reusable after the campaign, so a third party can adopt them for real phishing.
- Keeping raw event logs and handling lists forever, long past the retention date in the scope record.
- Testing only the click and ignoring the report path, then concluding people "failed" when reporting was broken.
- Announcing the programme as a gotcha contest, which teaches people to hide mistakes instead of reporting real mail.

## Lure taxonomy by pretext class

MITRE ATT&CK groups most phishing under Phishing (T1566), with
sub-techniques for Spearphishing Attachment (T1566.001),
Spearphishing Link (T1566.002), Spearphishing via Service
(T1566.003), and Spearphishing Voice (T1566.004). A pretext class
is narrower than a sub-technique: it is the story the message
tells. Classify every template by class before approval, because
the class decides which controls should have stopped it, which
detection signals are realistic, and whether the theme is even
permitted in a simulation.

| Pretext class | Typical delivery | Attacker goal in real attacks | Simulation status |
|---|---|---|---|
| Credential harvest (fake sign-in) | Link to a cloned login page | Password, then reuse or resale | Conditional: discard-only page only |
| Session capture (AiTM lure) | Link to a reverse-proxy login clone | Authenticated session cookie, MFA already satisfied | Teach and simulate the lure only; never proxy a real IdP |
| Document-share notification | Link or attachment mimicking a share notice | Click, sign-in, or file download | Approved when generic and low pressure |
| Invoice / payment process | Attachment or link, finance pretext | Payment diversion, loader delivery, credential entry | Conditional: internal process topic, no real supplier impersonation |
| IT helpdesk / account notice | Mail, chat, or voice | Password reset, MFA approval, remote-tool install | Conditional: no tight fabricated deadline |
| MFA fatigue setup | Repeated real push prompts plus a follow-up message | One approved push (ATT&CK T1621, MFA Request Generation) | Explain in training; do not generate real push floods |
| Executive request (BEC style) | Short mail or chat from a spoofed or compromised account | Urgent payment, gift-card purchase, sensitive data reply | Conditional: sparing use, sponsor approval, no pay or family pressure |
| Meeting / calendar invite | Invite with a link or attached invite file | Click, credential entry, malware delivery | Approved when no urgency is fabricated |
| Delivery / logistics notice | Mail or message with a tracking link | Credential entry, payment detail entry, download | Approved as a neutral operational pretext |
| Software update / IT tooling | Mail, chat, or fake update prompt | Installer or remote-access tool execution | Conditional: never deliver a real executable |
| OAuth consent request | Link to a real consent screen for a malicious app | Granted app permissions and mailbox or file access (related: T1528, Steal Application Access Token) | Conditional: use a mock consent screen, never a live malicious app grant |
| Reply-chain hijack | Reply inside a real, previously legitimate thread | Trust transfer to a malicious link or attachment | Design discussion and tabletop use; do not hijack real threads in simulation |
| QR-code lure (quishing) | QR image in the body or in a PDF attachment | Scan on a personal phone, then credential entry | Conditional: landing must be discard-only and mobile-safe |
| Callback lure (TOAD) | Benign-looking mail or notice with only a phone number | Victim calls the attacker, who talks them into access or payment | Conditional: agreed number only, staffed by the test team |
| Collaboration-platform lure | Teams or Slack message, invite, or file share | Click, download, consent, or chat-based social engineering | Conditional: only inside the agreed test tenant or workspace |
| Attachment loader | Malicious document, archive, or shortcut file | Code execution and follow-on intrusion | Out of scope for this skill's simulations beyond inert test files |

Taxonomy rules:

- One template, one primary class. A lure that is both a document
  share and a credential harvest is recorded as the class of its
  final payload step, with the entry step noted separately.
- The class, not the subject line, drives the expected-control
  column in the report: a consent lure should be judged against
  app-consent policy, not against link rewriting.
- Banned themes override class approval. An invoice lure that
  threatens pay stoppage is a banned payroll-emergency lure,
  whatever its class label says.
- Record difficulty per class, not per campaign in aggregate, so
  a later comparison never mixes an easy delivery notice with a
  hard reply-chain scenario.

## Adversary-in-the-middle phishing

Adversary-in-the-middle (AiTM) phishing replaces the static clone
page with a live reverse proxy between the victim and the real
identity provider. It matters because it defeats several widely
deployed second factors, and any modern simulation programme must
teach it accurately instead of pretending a password page is the
whole threat.

How a modern AiTM session capture works, step by step:

| Step | What happens |
|---|---|
| 1. Lure delivery | The victim receives a link to an attacker-controlled domain that visually matches the target service |
| 2. Proxy connection | The kit fetches the genuine sign-in pages from the real provider in real time and relays them to the victim |
| 3. Credential relay | The victim types their password into the genuine-looking flow; the kit forwards it to the real provider and logs it |
| 4. MFA relay | A one-time code, push approval, or other interactive challenge is relayed the same way, in real time |
| 5. Session issuance | Because authentication genuinely succeeded, the real provider issues normal session cookies or tokens |
| 6. Cookie harvest | The kit copies the session cookies as they pass through the proxy |
| 7. Session replay | The attacker imports the stolen cookies into their own browser session and resumes the authenticated session without repeating MFA |
| 8. Post-compromise use | The hijacked session is used for mailbox rules, data access, payment fraud, or further internal phishing |

Kit classes seen in published research and vendor reporting:

| Kit class | Examples documented publicly | Characteristics |
|---|---|---|
| Open-source reverse-proxy frameworks | Evilginx, Modlishka, Muraena | Configurable phishlets or templates per target service; operator-hosted |
| Phishing-as-a-service (PhaaS) platforms | EvilProxy, Tycoon 2FA, Rockstar 2FA | Subscription access, hosted infrastructure, built-in lure templates and session capture |
| Static clone kits (pre-AiTM) | Countless credential-harvest page packs | Copy the page only; cannot relay a live MFA challenge or capture a valid session |
| Hybrid kits | Clone front end plus real-time operator chat | A human operator talks the victim through MFA or consent steps the automation cannot handle |

Resistance facts, stated precisely:

| Authentication method | AiTM outcome | Why |
|---|---|---|
| Password only | Captured and replayed | The proxy sees and forwards the secret |
| SMS or voice code | Captured and relayed in real time | The code is entered into the proxied genuine flow |
| TOTP authenticator code | Captured and relayed in real time | Same relay property; the short validity window is enough for a live proxy |
| Push approval (approve / number matching) | Can be relayed or socially engineered in the live session | The victim is completing a real sign-in, just through the wrong origin |
| FIDO2 security key / passkey (WebAuthn) | Resists AiTM relay | The authenticator signs a challenge bound to the legitimate relying-party ID and origin; on the phishing domain the origin does not match, so no usable assertion for the real service is produced |
| Certificate-based / device-bound credentials | Resists casual replay | The credential is tied to a device or key the proxy does not hold |

Two qualifications keep the FIDO2 statement honest. First, the
protection is origin binding: a passkey registered for the real
service is simply not offered, or produces an assertion the real
service will reject, when the ceremony runs on the attacker's
domain. Second, AiTM resistance at sign-in does not fix a session
stolen by other means (endpoint malware, token theft from a
device), which is why token binding, device compliance checks,
and Continuous Access Evaluation remain complementary controls.

Detection signals defenders actually use against AiTM:

| Signal | Where it is observed | Notes |
|---|---|---|
| Newly registered or lookalike sign-in domain | DNS, certificate transparency, gateway | AiTM needs a plausible domain with valid TLS |
| Sign-in from an unfamiliar ASN, geography, or device | Identity provider sign-in logs | The victim's session and the replayed session rarely match |
| Impossible or improbable travel between sign-in and use | IdP risk detection | Cookie replay often happens from a different network entirely |
| Session used without a corresponding fresh sign-in pattern | IdP and application logs | Imported cookies skip the expected authentication telemetry |
| TLS and HTTP fingerprint mismatch for the claimed client | Proxy and application logs | The kit's relay stack differs from a real browser |
| Token replay flagged by risk engines | IdP (for example, Microsoft Entra ID Protection token-theft signals) | Detection quality varies by licence and configuration |
| Sudden mailbox-rule creation or unusual app consent after sign-in | Mailbox and audit logs | Common first post-hijack actions in BEC cases |

Simulation boundary for AiTM: an authorized programme teaches the
mechanics above, may show a clearly controlled demonstration
against a test tenant and test accounts owned by the programme,
and may send AiTM-style lures that land on discard-only mock
pages. It must never proxy a production identity provider, never
relay a real person's authentication, and never capture, import,
or replay a real session cookie.

## QR-code phishing (quishing)

In quishing, the malicious URL is encoded in a QR image instead
of written as a clickable link. Published gateway-vendor research
through 2023-2024 documented this as a fast-growing delivery
class precisely because it moves the click off the managed
device and around controls built for visible URLs.

| Property | Why it helps a real attacker | Defensive consequence |
|---|---|---|
| URL hidden inside an image | Classic URL extraction and rewriting never see the destination | Gateways need QR decoding and image analysis, not only link scanning |
| QR placed in a PDF attachment | Body-text and link inspection both miss it | Attachment rendering must include image-content inspection |
| Victim scans with a personal phone | The landing page opens outside corporate proxy, EDR, and browser controls | Mobile and unmanaged-device policy becomes part of mail defence |
| Small, plausible pretexts | Parking, MFA enrolment, document access, and HR notices suit a "scan to continue" story | Training must name the scan itself as the click-equivalent |
| Destination can chain through redirects | First hop looks benign to scanners that do decode it | Detonation must follow the full redirect chain |

Detection and control notes:

- Gateways that decode QR images can extract, rewrite, and
  detonate the destination like any other URL; verify this
  capability in a campaign instead of assuming it.
- A QR code in external mail is itself a reportable cue worth
  teaching: legitimate internal processes rarely require scanning
  a code from an email to reach a sign-in page.
- Landing telemetry for a quishing simulation must record the
  scan event separately from a click, because the device, client,
  and network are usually different.
- Report-rate measurement stays valid: the recipient can report
  the mail from the inbox without ever scanning the code, and
  that report is the behaviour the programme wants.

## Collaboration-platform phishing

Phishing has followed users into chat platforms. ATT&CK covers
much of this under Spearphishing via Service (T1566.003), and
vendor reporting has documented state-linked and criminal
campaigns abusing Teams external access and chat invites.

Microsoft Teams classes:

| Class | Mechanism | Primary control |
|---|---|---|
| External-tenant chat lure | A message or meeting invite arrives from an external tenant with a convincing display name | External access policy, tenant allow-listing, external sender labelling |
| Malicious file via chat or channel | A file is shared directly or via a SharePoint or OneDrive link | File detonation, sharing-link policy, download controls |
| Meeting-invite lure | A calendar or meeting invite carries the malicious link or dial-in story | Invite link scanning, lobby and join policies |
| Helpdesk impersonation in chat | An attacker posing as IT asks for MFA approval, a reset, or a remote tool | Verified internal helpdesk process, no-approval-by-chat rule |
| Guest-invite lure | A guest invitation pulls the victim into an attacker tenant where content is staged | Guest access review, tenant restrictions |

Slack classes:

| Class | Mechanism | Primary control |
|---|---|---|
| Slack Connect lure | A shared-channel invitation from an external workspace carries the pretext | Slack Connect approval settings, external workspace review |
| Malicious app / consent lure | A victim is asked to install or authorize a workspace app | App installation approval, OAuth scope review |
| Webhook or bot impersonation | A message appears to come from a trusted internal bot or integration | Webhook secret hygiene, app identity verification |
| File-share lure | A malicious file or link is posted in a channel the victim trusts | File scanning, link expansion, channel membership review |
| Direct-message social engineering | A spoofed executive or IT persona chats in real time | Display-name caution training, out-of-band verification habit |

Simulation notes for both platforms: run the exercise only
inside the agreed tenant or workspace, with test accounts where
the platform allows it; record message delivery, click, and
report events from the platform's own audit tooling; and agree
in advance how a recipient reports a suspicious chat message,
because many organizations have a mail report button but no
equivalent chat reporting path — finding that gap is a legitimate
campaign finding in itself.

## Callback phishing

Callback phishing, also called telephone-oriented attack delivery
(TOAD) in vendor reporting, removes the link and the attachment
entirely. The message — often an invoice, subscription renewal,
or order notice — gives only a phone number and a reason to call
it. The social engineering happens in the voice call, where a
fake agent talks the victim into installing remote-access
software, visiting a page, or making a payment. Campaigns in
this pattern were widely reported from 2021 onward, including
operations that later handed victims off to ransomware affiliates.

| Property | Consequence for defence |
|---|---|
| No URL and no attachment | Link rewriting, detonation, and attachment sandboxing have nothing to evaluate |
| Benign message content | Content filters see a short, clean notice; the malice is in the phone call |
| Victim initiates the call | The victim arrives pre-persuaded that the number is legitimate |
| Voice channel pressure | Real-time conversation defeats the pause-and-inspect habit taught for mail |

Simulation boundaries: use only a number controlled by the test
team, staffed during the sending window; script the call to the
same banned-theme rules as any template (no pay, health, family,
or legal threats); record call volume and time-to-report as the
metrics, never the caller's identity in the headline report; and
end every call with the same kind debrief as a landing page.

## Email authentication interplay by class

SPF, DKIM, and DMARC answer one narrow question: is this message
authorized to use the domain in its visible From header? They do
not judge whether the message is honest. The per-class realities
below are the ones a campaign report must state correctly.

Mechanics, briefly:

| Mechanism | What it checks | Alignment requirement |
|---|---|---|
| SPF | Whether the sending IP is authorized for the envelope sender (MAIL FROM) domain | DMARC passes if the authenticated domain aligns with the From domain |
| DKIM | A cryptographic signature over headers and body, keyed by the signing domain (d=) | DMARC passes if the signing domain aligns with the From domain |
| DMARC | Policy for the From domain when neither aligned SPF nor aligned DKIM passes | Policy is none, quarantine, or reject; subdomain and organizational-domain rules apply |

Per-class interplay:

| Attack or lure class | SPF / DKIM / DMARC reality |
|---|---|
| Direct spoof of a protected domain | Fails alignment and is rejected or quarantined where the receiver enforces the published policy |
| Lookalike (cousin) domain | Passes all three for its own domain, because the attacker controls that domain's DNS; authentication proves domain control, not legitimacy |
| Compromised legitimate account | Passes all three; the mail genuinely comes from the real account and infrastructure |
| Legitimate third-party service abused | Often passes, because the service is an authorized sender for its own or the customer's domain |
| Reply-chain hijack | Passes; it is sent from the real account inside a real thread |
| Display-name impersonation (real address differs) | Authentication may fully pass for the actual sending domain; only the display name carries the impersonation |
| Forwarded legitimate mail | SPF commonly breaks on forwarding; DKIM usually survives if the message is unmodified — a false-failure reality, not an attack signal by itself |
| Mailing-list mail | SPF breaks and DKIM may break when the list rewrites the body or subject; ARC was designed to carry the original results through such handling |
| QR, callback, and collaboration lures | Authentication is often fully passing or simply not applicable to the channel; the lure's danger sits outside what these protocols evaluate |

Report wording rule: never write that a message "passed DMARC,
so it looked legitimate" as if that were a control failure.
State which class applied — for a lookalike domain or a
compromised account, passing authentication is the expected
result, and the failed control, if any, is elsewhere: lookalike
detection, banner coverage, account protection, or reporting.

## Per-class detection and reporting metrics

For an authorized simulation programme, measure detection and
reporting per lure class, not only in aggregate. Aggregate-only
numbers hide exactly the classes the organization is worst at
catching.

| Class | Technical detection to validate | User-reporting metric to track |
|---|---|---|
| Credential harvest | Gateway verdict, link rewriting, landing-page block | Report rate and time to first report for the template |
| AiTM lure | Lookalike-domain detection, IdP impossible-travel and token-replay signals on test accounts | Report rate; whether any reporter named the wrong-domain cue |
| Document share | Share-link detonation, attachment sandbox verdict | Report rate, split by link clickers versus non-clickers |
| Invoice / payment | Attachment verdict, payment-process verification control | Report rate plus finance-team escalation rate |
| OAuth consent | App-consent policy prompt, admin approval workflow, audit alert on new grant | Rate of decline-and-report versus silent abandonment on the mock consent screen |
| QR code | QR decoding in gateway, decoded-URL detonation, mobile landing block | Report rate without scanning; scan rate recorded separately |
| Callback | Gateway note that no scannable payload exists; call-centre report path | Rate of reports about the message; calls placed to the test number |
| Collaboration platform | Platform audit log, external-sender labelling, file detonation | Chat-report rate via the agreed path; time to first chat report |
| MFA fatigue (training scenario) | IdP push-flood detection, number-matching enforcement | Rate of deny-and-report behaviour in the tabletop or drill |
| Reply-chain scenario | Thread-anomaly detection, if any is deployed | Out-of-band verification rate in the tabletop exercise |

Cross-class metric rules:

- Report click-to-report and report-to-click ratios per class: a
  class can show a low click rate and still be a failure if
  almost nobody reported it.
- Track time to first report per class, and time from first
  report to defensive action; both are system metrics, not
  individual scores.
- Record control outcomes beside human outcomes for every class,
  so a class that the gateway blocked outright is not credited
  to user vigilance.
- Compare classes only within the same campaign and population;
  difficulty and context differ too much across classes for
  league-table reporting.
- State explicitly where a class was taught or tabletop-tested
  rather than live-simulated (AiTM, MFA fatigue, reply-chain),
  so nobody mistakes a discussion result for a measured rate.

## Worked walkthrough

> [!CAUTION]
> Consent-based simulation only, on test accounts, with a
> discard-only landing page. No credential is collected, stored,
> validated, or replayed at any point in this walkthrough.

Authorized lab example: five seed/test mailboxes you own, one
approved template, and a local landing page that records only that a
test token was visited.

1. **Scope record.** Population = five named test accounts;
   exclusions, banned themes, halt contact, and data-deletion date
   written down before anything is sent.
2. **Discard-only landing page.** The page has no password field at
   all — it is a training page ("This was a simulation") that logs
   the per-recipient test token and timestamp, nothing typed.

```python
# lab_landing.py -- stdlib only; logs token visits, collects nothing.
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
import datetime

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        token = parse_qs(urlparse(self.path).query).get("t", ["?"])[0]
        print(datetime.datetime.now(datetime.timezone.utc).isoformat(),
              "visit", token)          # token + time only, no secrets
        body = b"<h1>This was a simulation.</h1><p>No data was collected.</p>"
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers(); self.wfile.write(body)
    def log_message(self, *a): pass    # suppress default request logs

HTTPServer(("127.0.0.1", 8767), H).serve_forever()
```

3. **Pilot.** Send to the seed accounts first; verify delivery,
   token logging, the report-button path, and that proxy/app/error
   logs contain no typed secrets (there is nowhere to type one).
4. **Measure honestly.** Denominators are delivered messages;
   report click and report rates separately, with the template's
   difficulty stated. Five test accounts prove the pipeline, not a
   population rate — say exactly that.
5. **Close out.** Aggregate, no-blame summary; raw token log deleted
   on the scheduled date; landing page and domains retired.

## Sources & references

- CISA, NSA, FBI, MS-ISAC, *Phishing Guidance: Stopping the Attack
  Cycle at Phase One* — credential-theft vs malware-delivery
  tactics, defender and manufacturer mitigations.
  https://www.cisa.gov/resources-tools/resources/phishing-guidance-stopping-attack-cycle-phase-one
- NCSC, *Phishing attacks: defending your organisation* — four
  mitigation layers and the limits/punitive risks of simulations.
  https://www.ncsc.gov.uk/guidance/phishing
- NIST SP 800-50 Rev. 1, *Building a Cybersecurity and Privacy
  Learning Program* (2024) — learning-program lifecycle, metrics,
  non-punitive exercise design.
  https://csrc.nist.gov/pubs/sp/800/50/r1/final
- MITRE ATT&CK, *Phishing (T1566)* and sub-techniques
  T1566.001-.004 — technique taxonomy for lure classification.
  https://attack.mitre.org/techniques/T1566/
- IETF RFC 7489, *Domain-based Message Authentication, Reporting,
  and Conformance (DMARC)* — anti-spoofing policy evaluation.
  https://www.rfc-editor.org/rfc/rfc7489
- IETF RFC 7208, *Sender Policy Framework (SPF)* — authorised-sender
  checks behind email-authentication interplay.
  https://www.rfc-editor.org/rfc/rfc7208
- IETF RFC 6376, *DomainKeys Identified Mail (DKIM) Signatures* —
  message signing verified alongside SPF/DMARC.
  https://www.rfc-editor.org/rfc/rfc6376
- NIST TN 2276, *NIST Phish Scale User Guide* — cue counting and
  premise alignment for rating template difficulty before comparing
  click rates. https://csrc.nist.gov/pubs/tn/2276/final

## Self-check

- [ ] Scope record complete and approved before any active step.
- [ ] Population named, frozen, exclusions applied and checked.
- [ ] Every template passed the banned-theme review (no health,
      family, payroll-emergency, or other banned lures).
- [ ] Landing pages discard secrets by design, proven in app,
      proxy, analytics, and error logs.
- [ ] No typed secret was stored, validated, or replayed anywhere.
- [ ] Pilot completed on seed and friendly accounts only.
- [ ] Waves sized to support capacity, halt rehearsed and logged.
- [ ] Metrics computed from delivered counts, with limits stated.
- [ ] Report is aggregate and no-blame, with no identifiable
      small-group breakdowns.
- [ ] Evidence -> Finding -> Path chain holds for every claim.
- [ ] Domains retired or quarantined, raw data deletion scheduled.
- [ ] Defence follow-ups are owned, dated, and control-focused.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*

<!-- usage:start -->


## Paket skrip — cara pakai

offensive-phishing - adversary-in-the-middle reverse proxy.

**Prasyarat:** Python 3.9+ dan repo ini sudah di-clone. Tidak ada dependensi
eksternal; semua modul memakai stdlib. Skrip berjalan sama di Android (Termux atau
Harness), Linux, macOS dan Windows — shell dan path dipilih otomatis lewat
`mred.sysinfo`.

Berkas alat: `scripts/offensive_phishing.py`

### Langkah 1 — cek alatnya ada

```bash
python3 tools/muse-run.py phishing --help
```

Sinopsis: `usage: offensive_phishing [-h] [--listen LISTEN] [--bind BIND] --target TARGET [--cert CERT] [--key KEY] [--out OUT]`

### Langkah 2 — jalankan dari root repo

```bash
python3 tools/muse-run.py phishing --listen 1
```

Tambahkan `--evidence ./evidence` untuk menyimpan bukti JSONL/TSV berstempel
waktu. Semua temuan yang mau masuk laporan harus lewat folder ini.

```bash
python3 tools/muse-run.py phishing --evidence ./evidence
```

### Langkah 3 — baca hasilnya

- exit code `0` = alat selesai, bukan berarti target rentan
- exit code `1` = gagal jalan (argumen salah, target tidak merespons, atau nol temuan)
- output manusia ada di stdout, bukti mesin ada di `evidence/`

### Opsi

| Opsi | Arti |
|---|---|
| `--help` | show this help message and exit |
| `--listen LISTEN` | — |
| `--bind BIND` | — |
| `--target TARGET` | https://login.target.tld |
| `--cert CERT` | — |
| `--key KEY` | — |
| `--out OUT` | — |

### Kalau gagal

| Gejala | Penyebab | Tindakan |
|---|---|---|
| `tidak ada script` | nama salah | `python3 tools/muse-run.py --list` |
| timeout | target lambat / filter | naikkan `--timeout`, pakai proxy |
| `ModuleNotFoundError: mred` | dijalankan bukan dari root | `cd` ke root repo |
| nol temuan | bisa jadi target aman | cek manual sebelum menyimpulkan |
<!-- usage:end -->
