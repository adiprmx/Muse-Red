# How Cloud Identity Works: Who You Are When Nothing Is Yours

*You are here: Library ▸ Cloud & Kubernetes ▸ Cloud Foundations — up to the [Cloud Foundations index](README.md) · [Cloud branch](../README.md) · [Library front door](../../README.md)*
**Level:** <kbd>Going deeper</kbd> — assumes the trunk foundations (Library chapters 01–03); every new term is still explained at first use.

```mermaid
flowchart LR
    A["Library"] --> B["Cloud and Kubernetes"]
    B --> C["Cloud Foundations"]
    C --> D["How Cloud Identity Works"]
```

From the foundations you know what a server is: a computer that
waits for requests and answers them. The cloud begins with a
simple twist — the server is not yours. It sits in a building
you will never enter, owned by a company whose name is on the
invoice rather than on a deed in your drawer. And yet, when
something goes wrong in that rented world, investigators never
ask "which machine failed?" They ask the question the rest of
this Library asks: *who did this, and what were they allowed
to do?* In the cloud that question matters more, not less,
because there is no office door to lock and no cable to
unplug. There is only <mark>identity</mark> — the name a person,
a program, or a machine acts under — and the written permissions
attached to that name. This chapter builds that idea slowly:
what you are actually renting, where your responsibility ends
and the provider's begins, who the actors are, how permission is
written down, how long the keys last, how identities arrive from
outside, where a machine keeps its own identity, how privilege
grows by walking a graph of permissions, and how the defender
watches all of it in the cloud's memory.

> [!NOTE]
> **At a glance:** In the cloud you rent computers, the provider
> secures the building, and identity is the real perimeter —
> every action is taken by a principal, under a policy, with a
> credential, and every one of those actions is written down.
> - The split: the provider secures the physical world and the
>   platform underneath; you secure the identities, permissions,
>   and data you place on top of it.
> - The actors: users, roles, service accounts, and managed
>   identities — people and workloads alike act as principals.
> - The danger shape: a long-lived key that never expires, a
>   policy granting more than the job needs, or a metadata
>   endpoint handing a machine's identity to whoever asks.

**Before you start:** you need the trunk foundations first —
[02 · Networks, systems, and identity](../../02-foundations-networks-systems-and-identity.md),
where identity from zero lives: what an account is, what
authentication proves, and how authorisation differs from it.
Chapters 01 and 03 in the same Library root folder help as well.
Everything cloud-specific — principals, policies, federation,
metadata — is explained in ordinary words at first use here.
You also need permission: everything in this chapter is written
for cloud accounts you own or are explicitly scoped into.

> [!CAUTION]
> **The gate:** Cloud accounts are other people's property
> boundaries — an account ID is a fence line, not a suggestion.
> Test only accounts you own or are scoped into, in writing,
> before the first active step.

**The full reference:** this chapter is the guided walk; the
complete, dense reference it is drawn from — the privilege
escalation catalogue, metadata abuse variants, cross-account
pivot map, and per-provider attack surfaces — is the skill file:
[Arsenal/cloud/offensive-cloud/SKILL.md](../../../Arsenal/cloud/offensive-cloud/SKILL.md).
When this chapter walks one path, the skill is where the whole
map lives.

## First, the permission gate — in plain words

> **The big idea:** A cloud account is a property boundary, and
> the written scope is the only thing that turns crossing it
> into testing.

Before any console is opened, the operator — the authorised
tester in this story — records the work in writing:

| Field | What to record |
|---|---|
| Accounts | Every in-scope account, subscription, or project ID, in full |
| Starting principals | Each credential or role provided, and who issued it |
| Permitted actions | Read-only enumeration only, or active proof, stated plainly |
| Prohibited actions | Anything destructive, billable at scale, or touching other tenants |
| Cross-account rules | Whether pivoting into a second in-scope account may be shown or only mapped |
| Data rules | Proof markers only; no bulk download, no personal data kept |
| Time window | Approved testing hours, and the timezone used in the logs |
| Cost guardrails | Resource types that may not be created, regions allowed, spend alerts |
| Emergency contact | Who can revoke credentials and halt testing, and how to reach them |
| Evidence location | Where raw API output and notes will be stored |

The rules that follow from that record, in everyday language:

- A credential you *find* does not extend your scope. A key
  discovered in a storage bucket, a disk image, or a repository
  belongs to whatever account it belongs to; if that account is
  not on the list above, stop and ask — do not test it.
- Shared and vendor accounts are out of scope unless named.
  Mapping a trust relationship is one act; exercising it is
  another, and only the second one needs the third party's own
  authorisation.
- Management accounts, billing accounts, and identity providers
  are separate scope decisions, never implied inclusions.
- Every active step should be attributable: work as the provided
  test principal, tag created resources with the engagement
  identifier, and keep a timestamped action log.
- Prefer reversible proofs. Assume the role and show the new
  caller identity; attach a harmless test policy and detach it;
  create a tagged throwaway resource, delete it in the same
  session, and verify the deletion with a follow-up read.
- If a step would create persistent access — a new user, key,
  or trust — prefer a simulation, and proceed only when the
  scope explicitly allows persistence proofs.

One distinction to fix in your mind before we begin. A policy
that *looks* over-privileged is a lead, not a finding. A
finding exists only when the starting principal, the exact
policy statement that enables the step, the demonstrated
action, and the resulting privilege are all recorded. The
skill states this as its core principle, and this chapter
holds the same line throughout.

```diff
- A policy that looks over-privileged is a finding
+ A finding records the principal, the enabling statement, the demonstrated action, and the resulting privilege
```

## Renting computers: what "the cloud" actually is

> **The big idea:** The cloud is not a place in the sky — it is
> other people's computers, rented by the minute, run by API.

Strip away the marketing and the cloud is a rental agreement. A
provider — the three names you will meet most are
<mark>AWS</mark> (Amazon Web Services), <mark>Microsoft
Azure</mark>, and <mark>Google Cloud</mark> (GCP) — owns
enormous buildings full of computers, disks, and network cables.
You rent slices of that capacity: a virtual machine that behaves
like a small server, a bucket that behaves like an endless
folder, a database that behaves like a database you never have
to install. You pay by the minute or by the request, and you can
hand the slice back whenever you like.

Two consequences of renting shape everything else in this
chapter.

First, you never touch the machine. There is no keyboard to plug
in and no power button to hold down. Every interaction travels
through an <mark>API</mark> — the set of structured requests a
service accepts over the network — or through a web console and
command-line tools that are themselves just API clients in
nicer clothes. The API that configures the environment is
called the <mark>control plane</mark>: creating machines,
attaching disks, editing permissions. The traffic that flows
through the things you built — reading objects from a bucket,
querying your database — is the <mark>data plane</mark>. Hold
that pair of terms; escalation in this branch almost always
happens in the control plane, while the impact lands in the
data plane.

Second, renting means the boundary of "your system" is no
longer a building or a network you own. Dozens of customers'
slices may share one physical host. What separates your slice
from a stranger's is not a wall — it is the provider's software
checking, on every single API call, *which identity is asking*
and *whether that identity is allowed*. That check is the whole
game; the rest of this chapter is how it works and how it fails.

The shapes of renting, compared:

| What you rent | Plain-words picture | Who manages the machine itself |
|---|---|---|
| Virtual machine | A whole small computer, yours to administer | You patch and run the operating system |
| Managed service | A database, queue, or bucket that just works | The provider runs it; you configure and use it |
| Function | A snippet of code that runs when called | The provider runs everything except your code |
| Container platform | Your packed-up application, run at scale | Shared: provider runs the platform, you ship the boxes |

## The shared-responsibility split

> **The big idea:** The provider secures the building; your
> keys and permissions are yours — most cloud failures happen
> on your side of a line the provider drew clearly.

Every major provider publishes some version of the same bargain,
usually called the <mark>shared responsibility model</mark>.
The provider is responsible for the security *of* the cloud:
the physical buildings, the hardware, the network fabric, and
the software layer that carves one customer's slice away from
another's. You are responsible for security *in* the cloud:
the identities you create, the permissions you grant, the data
you store, and the configuration you choose. AWS states the
split in exactly these terms in its shared responsibility
documentation; Microsoft and Google publish their own versions
of the same division for Azure and Google Cloud.

| The provider secures | You secure |
|---|---|
| Physical buildings, guards, and cameras | The accounts and identities you create |
| Servers, disks, and network hardware | The permissions each identity is granted |
| The virtualisation layer between customers | The data you store and who may read it |
| The managed platform's own software | Your configuration choices on that platform |
| Patching the provider's own services | Patching the operating systems you run |
| The availability of the service itself | The keys and credentials you issue and keep |

Read the right-hand column again. Almost every famous cloud
breach lives there: a storage bucket left readable by the
public because of a configuration choice, an access key posted
in a public repository, a role granted far more than its job
needed. In none of those stories did the attacker defeat the
provider's building. They walked through a door the *customer*
had left open — which is why this Library teaches identity
before it teaches anything else on this branch.

```diff
- The cloud is secure because the provider is big
+ The provider secures the building; your keys and permissions are yours
```

> [!IMPORTANT]
> The split moves with the service shape. Rent a raw virtual
> machine and the operating system is yours to patch. Rent a
> managed database and the provider patches the engine — but
> the accounts, passwords, and access rules on that database
> are still yours. Before assessing any service, name which
> side of the line each layer sits on; arguing about a failure
> without that map is how reports go wrong.

A second, quieter consequence: because the provider runs the
platform, the provider also *sees* the platform. Every control
plane call is an event, recorded in an audit log you can read.
That log — the cloud's memory — is the defender's home ground,
and the last section of this chapter is devoted to it.

## Identity is the real perimeter

> **The big idea:** When there is no office and no owned
> network, the question "who is asking, and may they?" becomes
> the wall itself.

Older security thinking drew a <mark>perimeter</mark> — a
boundary, usually a network edge with a firewall on it — and
trusted whatever was inside. The cloud dissolves that picture.
Your rented machines may have no meaningful "inside": a storage
bucket is reached over the public internet by design, an API is
called from wherever the caller happens to be, and a workload
in one account talks to a database in another. What every one
of those interactions still has, without exception, is an
identity making the request and a policy deciding the answer.

So the working definition for this whole branch:

- <mark>Authentication</mark> answers *who is asking* — the
  credential presented proves an identity, the way the trunk's
  chapter 02 first framed it.
- <mark>Authorisation</mark> answers *what that identity may
  do* — the policies attached to it are evaluated, and the
  request is allowed or denied.
- The <mark>effective permissions</mark> are what remains after
  every applicable policy has had its say — often very different
  from what any single policy document appears to grant.

That third term deserves a pause. A principal's real power is
never read off one document. Identity policies grant; resource
policies — the rules written on the bucket or key itself — can
grant or deny independently; boundaries and organisation-wide
policies can cap what any grant may reach. The skill calls
reading one policy and stopping the most common evaluation
pitfall across all three providers, and it is: the console
shows attached policies, not effective permissions, and the gap
between those two views is exactly where escalation findings
live.

```mermaid
flowchart TD
    A["A request arrives at a cloud API"]
    B["Who is asking - the principal"]
    C["What credential proves it"]
    D["Evaluate every applicable policy"]
    E{"Allowed or denied"}
    F["The action runs"]
    G["The request is refused"]
    H["Either way - the call is written to the audit log"]
    A --> B
    B --> C
    C --> D
    D --> E
    E -->|"allowed"| F
    E -->|"denied"| G
    F --> H
    G --> H
```

> [!NOTE]
> Notice the last box. Allowed or denied, the call is written
> down. Identity being the perimeter means identity is also the
> evidence trail — a fact the defender's section builds on.

## Principals: who (or what) is acting

> **The big idea:** A principal is any identity that can act —
> a person, a program, or a machine — and in the cloud most
> principals are not people at all.

The actor in a cloud request is called a <mark>principal</mark>.
Humans are principals, but they are the minority. Every virtual
machine, function, and container that needs to read a bucket or
call an API also acts under an identity of its own, because the
API will ask it the same question it asks you. The families,
in plain words, with each provider's own name for them — the
skill insists on provider vocabulary in evidence, because a
role, a role assignment, and a binding are three different
objects in three different systems:

| Principal kind | Plain-words picture | AWS name | Azure name | GCP name |
|---|---|---|---|---|
| Human user | A person with a login | IAM user | Entra ID user | Google account |
| Assumed role | A hat a principal puts on for a while | IAM role | Role assignment on a scope | Service account impersonation |
| Workload identity | The identity a machine or app runs as | IAM role on an instance profile | Managed identity | Service account |
| Service account | A login that belongs to an application, not a person | IAM role or user for a service | Service principal | Service account |
| Federated identity | An outsider vouched in by a trusted issuer | Federated session via an identity provider | Federated identity credential | Workload identity pool identity |

A <mark>role</mark> is not a person and not a login. It is a
bundle of permissions with a sign-up sheet — a trust policy —
saying who may wear it. A principal *assumes* a role, receives
temporary credentials for it, and acts with the role's
permissions until the session expires. Roles are how the cloud
prefers work to be done: no permanent identity for the job,
just a hat that is picked up and put down.

A <mark>service account</mark> is an identity that belongs to
an application. The nightly backup job, the web server, the
deployment pipeline — each should act as itself, with exactly
the permissions its job needs, so its actions are attributable
to it and its compromise is bounded by its grants.

A <mark>managed identity</mark> is the provider-run refinement
of the same idea, named that way in Azure and mirrored in
spirit elsewhere: the platform itself issues and rotates the
workload's credentials, so no human ever holds — or leaks — a
key file for it. Where a managed identity exists, a stored
service-account key is usually a leftover worth questioning.

> [!WARNING]
> The default identities are the quiet trap. Providers create
> some service accounts automatically — the default Compute
> Engine service account in GCP is the textbook case — and
> workloads left running as a default account inherit whatever
> broad project roles that account carries. The skill treats
> "which workloads run as default accounts" as the blast-radius
> statement for every metadata finding, because a stolen
> machine identity is worth exactly what its account may do.

## Policies: permission slips in writing

> **The big idea:** Permission in the cloud is not a feeling or
> a job title — it is a written document, evaluated by machine,
> and the document is the ground truth.

A <mark>policy</mark> is a structured document — usually JSON,
the named-field text format the trunk introduced — that states
which actions a principal may perform, on which resources, and
sometimes under which conditions. An *action* is one API
operation, like reading an object. A *resource* is the thing
acted on, named by a long identifier string. The evaluation is
mechanical: request arrives, policies are gathered, the answer
falls out. There is no clerk to charm and no exception desk.

Here is one small, real policy document in the AWS IAM shape —
syntactically valid JSON, deliberately least-privilege shaped,
granting read-only access to one named storage bucket and
nothing else:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "ReadOneBucketOnly",
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:ListBucket"
      ],
      "Resource": [
        "arn:aws:s3:::example-reports-bucket",
        "arn:aws:s3:::example-reports-bucket/*"
      ]
    }
  ]
}
```

Read it the way the evaluator does:

- `Statement` is the list of individual permission slips; this
  document carries exactly one. (`Version` above it names the
  policy language revision — boilerplate in every AWS policy.)
- `Effect` is `Allow` — the other value is `Deny`, and an
  explicit deny outweighs any allow in AWS evaluation.
- `Action` names the two operations granted: reading an object,
  and listing the bucket's contents. Nothing else.
- `Resource` names the single bucket, and the objects inside
  it — two lines because the bucket and its contents are
  addressed differently. No wildcards across buckets, no other
  services, no write actions at all.

That shape — one job, one bucket, read only — is
<mark>least privilege</mark> in miniature: every principal
holds exactly the permissions its work requires, and no more.
The opposite shape is just as recognisable: an `Action` of
`"*"`, a `Resource` of `"*"`, the administrator grant. It is
sometimes legitimate for a true administrator. Attached to a
workload or a pipeline "to make the errors go away," it turns
any compromise of that principal into a compromise of the
account.

> [!TIP]
> When you review a policy, read the wildcards first. A `*` in
> the action list means "every operation this service has"; a
> `*` in the resource list means "every thing of this kind."
> Either one is a question to ask out loud. Both together, on
> a principal that runs code or answers requests, is the
> single most common shape of a serious finding on this branch.

The same document idea wears three dialects:

| Policy concept | AWS form | Azure form | GCP form |
|---|---|---|---|
| The grant document | Identity policy attached to a principal | Role definition assigned at a scope | Role bound in an allow policy |
| Who may wear a role | Trust policy on the role | Role assignment at a scope | Allow policy on the service account |
| The cap above grants | Permission boundary and SCP | Deny assignments, management-group inheritance | Deny policies, organisation policy constraints |
| The resource's own say | Resource policy on the bucket, key, or queue | Resource-scope assignments | Allow policy on the resource itself |

> [!NOTE]
> **Effective, not attached.** The skill's evaluation order for
> AWS runs: explicit deny, then organisation SCPs, then the
> permission boundary, then session policies, then resource
> policies, then identity policies. Azure subtracts through
> `NotActions` and deny assignments; GCP inherits bindings
> downward from organisation to folder to project. The provider
> differs; the lesson does not — never sign a finding off a
> single document.

## Credentials: long-lived keys versus temporary ones

> **The big idea:** A credential's danger is measured in time —
> a key that never expires is a secret that only has to leak
> once.

Identities are proved with <mark>credentials</mark>, and cloud
credentials come in two great families with opposite risk
shapes.

<mark>Long-lived credentials</mark> are keys that stay valid
until somebody deletes them: an AWS access key pair belonging
to an IAM user, a downloadable GCP service account key file,
an Azure service principal's client secret. They are simple
and portable — which is precisely their danger. They work from
anywhere, they survive password changes, and they are found,
again and again, in public code repositories, disk images,
build logs, and ticket attachments. Revoking the key stops
future use, but the skill notes a subtlety testers forget:
revoking a long-lived key does not revoke sessions already
minted from it — session revocation is a separate act.

<mark>Temporary credentials</mark> are minted for a session and
expire on their own: an assumed role's credentials, an SSO
sign-in session, a metadata-issued token. Lifetimes run from
minutes to a few hours. A leaked temporary credential is a
fire with a built-in extinguisher — still dangerous inside its
window, useless after it. This is why the providers push every
workload and most humans toward roles and federation: not
because temporary credentials cannot be stolen, but because
theft has a deadline.

| Credential kind | Lifetime | Typical home | If it leaks |
|---|---|---|---|
| Access key / service account key file | Until deleted | A config file, a CI secret store, a laptop | Works from anywhere until revoked; the classic breach opener |
| Client secret on an app registration | Until rotated or expired by policy | Application configuration | Same shape: portable, quiet, long window |
| Assumed-role session credentials | Minutes to hours | Memory of the process that assumed the role | Expires on its own; replay window is the session |
| Metadata-issued credentials | Minutes to hours, auto-rotated | The workload itself, fetched on demand | Expires fast, but renewable while the workload can be reached |
| Federated / SSO session | Minutes to hours | A browser or CLI session after sign-in | Bounded by session policy and sign-in controls |

```diff
- A long-lived key is fine because nobody knows it
+ A long-lived key only has to leak once; a temporary credential carries its own expiry
```

> [!IMPORTANT]
> For the tester, credential type changes the proof discipline.
> Note the type and lifetime on the identity card for every
> starting principal, record timestamps on every proof made
> with short-lived credentials so the evidence stays
> interpretable after expiry, and treat any credential found
> during testing as belonging to its own account's scope
> decision — found is not the same as authorised.

## Federation and SSO: bringing your own identity

> **The big idea:** Federation lets an identity proved somewhere
> else be exchanged for a short-lived cloud session — no second
> password, and no long-lived key to leak.

Nobody wants a second set of passwords for the cloud console.
<mark>Federation</mark> is the arrangement that avoids it: a
trusted <mark>identity provider</mark> — your company's sign-in
system, or a platform like GitHub for automated pipelines —
proves who someone is, and the cloud provider accepts that
proof and issues its own short-lived session in exchange.
<mark>Single sign-on</mark> (SSO) is the human-facing name for
the same experience: sign in once, at the door you already
trust, and walk into many rooms.

The exchange, step by step:

1. The principal signs in at the identity provider — a person
   with their company account, or a pipeline presenting its
   platform-issued token.
2. The provider issues a signed assertion or token stating who
   the principal is, and sometimes which group or repository
   the claim comes from.
3. The cloud provider checks the signature against its
   configured trust, and the claims against the trust's
   conditions.
4. If both pass, the cloud issues temporary credentials for a
   specific role — the session this chapter prefers.

The security of the whole arrangement lives in step 3's
conditions, and the skill's pivot catalogue names the classic
weakness plainly: a trust whose subject condition is too broad.
A CI role that trusts "any repository, any branch" from a
code-hosting platform can be assumed by a token minted in a
stranger's public repository. A trust with a per-customer
external identifier — AWS's <mark>external ID</mark>, a shared
secret demanded by the trust policy — collapses to obscurity
when that identifier is guessable or shared across every
customer of one vendor.

| Federation flavour | Who vouches | Typical session | Weak condition to look for |
|---|---|---|---|
| Workforce SSO | The company identity provider | Console and CLI access for people | One group granting admin in many accounts |
| CI/CD pipeline | The pipeline platform's token issuer | A deployment role in one account | Subject claim accepting any repo or any branch |
| Vendor / third-party access | The vendor's account, via an external ID | A support or integration role | External ID missing, guessable, or shared |
| Workload identity federation | Another cloud or a Kubernetes cluster | A service account or role session | Pool or issuer configured more broadly than the workload set |

> [!TIP]
> Reading a federation trust, read the conditions before the
> permissions. The far-side role's power matters, but the
> condition block is what decides *who on earth* can reach it —
> and "who" written too broadly is the finding, even when the
> role itself looks modest.

## The metadata service: the machine's own identity

> **The big idea:** A rented machine carries its identity at a
> fixed address inside itself — and anything that can ask on
> the machine's behalf can borrow that identity.

A workload needs credentials, but storing a key file on the
machine would recreate the long-lived key problem in its worst
neighbourhood. The providers' answer is the <mark>instance
metadata service</mark> — IMDS, in the AWS spelling — a small
service reachable only from inside the machine itself, at the
link-local address `169.254.169.254`. The workload asks it:
*who am I, and may I have credentials?* The service answers
with the identity attached to that machine and a set of
temporary credentials for it, rotated automatically. No key
file exists anywhere. Azure's managed identity endpoint and
GCP's metadata server at `metadata.google.internal` are the
same idea in their own dialects.

```mermaid
flowchart TD
    A["A workload starts on a rented machine"]
    B["It asks the metadata service at 169.254.169.254"]
    C["The service names the attached identity"]
    D["Temporary credentials are issued for that identity"]
    E["The workload calls cloud APIs as that identity"]
    F["Credentials expire and are quietly rotated"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

Elegant — and, by design, trusting. The metadata service
cannot tell the workload itself from *anything else that can
make the machine issue a request*. That gap is the classic
theft path, and the skill catalogues it as a first-class
family: a <mark>server-side request forgery</mark> (SSRF) flaw
in an application — the application can be talked into fetching
a URL of the attacker's choosing — is steered to the metadata
address, and the application helpfully fetches the machine's
own credentials and returns them. A misconfigured proxy can
forward the request. A container that shares the host's
network path can ask the host's metadata service and receive
the *host's* identity — usually far stronger than the
container's own. The harvested credential is then proved,
once, by resolving its caller identity, and testing stops:
roaming with a borrowed machine identity is a separate scope
decision, never a continuation.

The providers have hardened the doorway, each in its own way:

| Provider | The hardening | What it changes |
|---|---|---|
| AWS | IMDSv2: a token must first be requested with a PUT, and a hop limit caps how far the answer travels | Plain SSRF GET requests and most proxy forwards stop working |
| Azure | Requests must carry the `Metadata: true` header | Header-blind SSRF filters become a testable control |
| GCP | Requests must carry the `Metadata-Flavor: Google` header; legacy endpoints without the check are the classic prize | Old-style endpoints are the exposure to hunt for |

> [!WARNING]
> The hop limit deserves its own sentence, because it is the
> control that quietly decides the container question. A limit
> of 1 means the metadata answer dies at the machine itself; a
> limit of 2 or more lets containers and proxies reach the
> service as if they were the host. The skill's rule: verify
> from *inside* a container, not only from the host — a control
> checked from the wrong position is a control assumed, not
> tested.

## Privilege escalation: walking the permission graph

> **The big idea:** In the cloud, escalation is rarely a broken
> lock — it is a path through permissions that were each,
> individually, granted on purpose.

Return to the effective-permissions idea and look at it from
the other side. Draw every principal as a point, and draw an
arrow from principal A to principal B whenever some permission
lets A *become* B or *act with B's power*: A may assume B's
role; A may create a key for B; A may pass B's role to a
function A controls, and run code as B; A may edit a policy —
its own, or B's trust policy — and redraw the map itself. That
drawing is the <mark>permission graph</mark>, and
<mark>privilege escalation</mark> is simply a walk along its
arrows from a small principal to a large one. The skill
catalogues the arrows by permission primitive rather than by
branded path name, because the primitives are stable while the
counts in published catalogues keep being re-split.

The classic arrow shapes, at concept level:

| Arrow shape | The enabling permission, in plain words | Where the walk lands |
|---|---|---|
| Edit your own policy | May create a new version of a policy attached to you | You grant yourself the missing permission directly |
| Attach a policy | May attach policies to yourself or your group | You wear a stronger managed policy, then remove it |
| Assume a role | The role's trust policy names you, and its conditions are met | You act as the role until the session expires |
| Pass a role to compute | May hand a stronger role to a function or machine you can run | The workload's identity — the prize is the execution role, not you |
| Create credentials for another | May mint a key or token for a stronger principal | You act as that principal directly |
| Impersonate a service account | May request tokens for a service account (GCP's Token Creator shape) | Every workload identity under a broad binding |
| Edit a trust or binding | May rewrite who may assume or impersonate | You add yourself to the sign-up sheet, then walk in |
| Read a secret and reuse it | May read a stored credential belonging to another system | Sideways, into whatever that secret unlocks |
| Climb through a directory group | May add yourself to a group that carries assignments | The group's inherited roles become yours |

```mermaid
graph TD
    A["Low-privilege principal"]
    B["May assume a mid-tier role"]
    C["Role may pass a stronger role to a function"]
    D["Function runs as the strong role"]
    E["Strong role may edit policies"]
    F["Account-level control"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

Read the chain the way the skill insists findings be read:
each arrow exists because one written statement allows it, and
a complete finding names the starting principal, the enabling
statement at every hop that matters, the demonstrated action,
and the resulting privilege. Chained paths are recorded as one
attack path, not as scattered observations.


What stops a walk? The same caps that made effective
permissions smaller than attached ones: a permission boundary,
an organisation policy that denies the action outright, a trust
condition demanding an external ID or MFA context the session
lacks, a perimeter that lets impersonation succeed while the
data path still refuses. A blocked path is a finding too — the
control, named, with the step it blocked.

```diff
- Privilege escalation means exploiting the cloud provider's software
+ Privilege escalation means walking permission edges the customer's own policies created
```

> [!IMPORTANT]
> Proof discipline for this family is the strictest in the
> skill. Work least invasive first — simulation, then read-only
> proof, then the minimal active step the scope allows. Assume
> the role and immediately show the new caller identity. Plant
> canary secrets instead of ever reading real ones. Create only
> tagged throwaway resources, delete them in the same session,
> and verify the deletion. One proved hop, recorded completely,
> outweighs ten plausible ones.

## The defender's view: the cloud remembers

> **The big idea:** Every API call is written down — the audit
> log is the cloud's memory, and defence is the discipline of
> actually reading it.

Because everything in the cloud happens through APIs, everything
can be logged, and by default the management story largely is.
AWS records control-plane activity in <mark>CloudTrail</mark>;
Azure in its Activity Log; Google Cloud in Cloud Audit Logs.
Together they are the <mark>audit log</mark> family — the
cloud's memory of who did what, from where, and when. The
defender's questions all start there. Did the escalation step
appear? Under which principal, at what time, from which source?
Is anyone alerting on role assumptions by unusual principals,
on policy edits, on key creation for another user?

The honest gaps are part of the picture, and the skill names
them as findings in their own right:

- <mark>Data-access logging</mark> — the record of reads and
  writes *inside* services, as opposed to management calls —
  is off by default in places, and must be deliberately enabled.
- Some identity calls surface only there: GCP service account
  impersonation, for example, is visible in Data Access logs
  for the IAM Credentials API, which must be switched on.
- Retention is finite; a log that keeps seven days remembers
  nothing about last month's quiet escalation.
- A proof that was never logged is a detection finding — and a
  proof the operator never *checked* for is unfinished work.

The tester's closing duty follows directly: confirm every
active step appears in the audit log with the test principal
and correct timestamp, hand the owner the action log and the
exact queries that found the test activity — ready to become
detections — and flag every gap between what was done and
what was recorded.

| Defender's check | What "good" looks like | The gap worth reporting |
|---|---|---|
| Management events logged | Every control-plane call recorded by default | A proven step missing after the normal delivery delay |
| Data-access logging | Enabled for the sensitive services in use | Impersonation or secret reads invisible by configuration |
| Alerting on identity events | Role assumption, policy edit, and key creation raise alerts | Events recorded but watched by no one |
| Retention | Long enough to investigate a slow discovery | Retention shorter than the likely detection delay |
| Test activity separable | Engagement actions attributable to the test principal | Test noise and real incidents indistinguishable |

> [!TIP]
> The defender's habit that costs the least and catches the
> most: review the identity events first. New keys, new trust
> conditions, new role assumptions, and policy edits are rare,
> small in volume, and almost never innocent when unexpected —
> a far better signal-to-noise ratio than raw request counts.

Step back and the chapter's arc closes. You rent computers you
will never touch; the provider secures the building, and
everything above the platform is yours. Because there is no
wall, identity is the perimeter: principals act, policies
decide, credentials prove — briefly, if you design them well.
Privilege grows along the edges your own policies drew, which
means it can be audited on paper before it is ever walked in
anger. And over all of it sits the memory: every call recorded,
waiting for a defender who reads it. Who you are, when nothing
is yours, turns out to be the only thing that was ever really
yours to secure.

## Sources & references

> **The big idea:** Every provider claim in this chapter traces
> to that provider's own documentation — start there, not with
> retellings.

- **The full reference for this branch:** [offensive-cloud](../../../Arsenal/cloud/offensive-cloud/SKILL.md)
  — the operator skill this chapter is drawn from: escalation
  catalogue, metadata variants, cross-account pivot map, and
  per-provider attack surfaces.
- **AWS — IAM User Guide:** https://docs.aws.amazon.com/IAM/latest/UserGuide/introduction.html
  — users, roles, policies, and how AWS evaluates them.
- **AWS — Shared Responsibility Model:** https://aws.amazon.com/compliance/shared-responsibility-model/
  — the provider-secures / customer-secures split, in AWS's words.
- **AWS — Instance Metadata Service configuration:** https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.html
  — IMDSv1 and IMDSv2, tokens, and hop limits, from the source.
- **AWS — CloudTrail User Guide:** https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-user-guide.html
  — what is recorded, where, and for how long.
- **Microsoft Learn — Azure RBAC overview:** https://learn.microsoft.com/en-us/azure/role-based-access-control/overview
  — role definitions, assignments, and scopes in Azure's model.
- **Microsoft Learn — Managed identities for Azure resources:** https://learn.microsoft.com/en-us/entra/managed-identities-azure-resources/overview
  — the platform-issued workload identity, in Microsoft's terms.
- **Google Cloud — IAM overview:** https://cloud.google.com/iam/docs/overview
  — principals, roles, and allow policies in GCP's model.
- **Google Cloud — Service accounts:** https://cloud.google.com/iam/docs/service-account-overview
  — workload identities, impersonation, and key management.
- **Trunk foundations:** [02 · Networks, systems, and identity](../../02-foundations-networks-systems-and-identity.md)
  — identity from zero, the ground this chapter stands on.

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
