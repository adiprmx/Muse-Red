---
name: database-security
description: Authorized database security assessment covering exposure, authentication, privilege, and configuration review across MySQL, PostgreSQL, Microsoft SQL Server, MongoDB, and Redis.
---

# Database Security Assessment
A complete methodology for assessing database exposure and configuration across MySQL, PostgreSQL, Microsoft SQL Server, MongoDB, and Redis on authorized engagements.

## Overview
> **The principle:** Databases hold the data every other control exists to protect, yet they are routinely the least examined layer of an environment.

Application testing stops at the login form, network scanning notes that a port is open, and the database itself — its accounts, its privileges, its network bindings, its audit settings, its dangerous features — goes unreviewed for years. This skill is the review that closes that gap.

A database security assessment answers five questions, in order:

1. **Exposure** — where can this database be reached from, by whom, over what network paths, encrypted or not?
2. **Authentication** — who can log in, with what strength of credential, from which hosts, and are there default, shared, stale, or over-broad accounts?
3. **Authorization** — what can each account actually do, and does any account hold power far beyond its application's real needs?
4. **Configuration** — which dangerous features are enabled: remote administration, file read/write from SQL, command execution, external calls, unauthenticated modes, verbose error and log leakage?
5. **Evidence and audit** — if something went wrong tomorrow, would the logs prove what happened, and are those logs protected from the database's own administrators?

**Level:** <kbd>Operator</kbd> · **Authorization:** <kbd>Required — gate before any active step</kbd>
Prerequisites and core concepts the assessor must already hold:
- SQL literacy on every engine in scope: catalog and system views,
  grant and role syntax, and how to read effective (inherited)
  privileges rather than only direct grants.
- Network literacy: listeners, binding, firewalls and security
  groups, TLS handshake and certificate verification, and the
  difference between offered, allowed and required encryption.
- Identity literacy per engine: each engine has a different
  authentication and authorization model (detailed under
  Techniques). There is no universal database account model.
- Operating-system literacy: the service account the engine runs
  as decides the blast radius of every file and command feature.
- Evidence discipline: settings are read back from the running
  server, not only from files, because dynamic changes drift
  from files and files drift from running servers.
Core concepts that recur through every phase:
- Capability is evidence: a dangerous privilege or feature is a
  finding on its own; demonstrating host compromise on production
  is never required to prove it exists.
- Chain over checkbox: severity follows the full path from
  reachability, through authentication, to privilege, to impact.
- The second copy decides: backups, replicas, snapshots and
  exports routinely carry the same data with weaker controls.
- Edition matters: audit, encryption and authentication features
  differ between community, enterprise and managed editions of
  the same engine. Record the edition with every finding.
Outdated-assumption warning: guidance written when MongoDB and
Elasticsearch shipped with no authentication by default, when
PostgreSQL md5 was the normal password method, or when Redis had
only a single shared password predates current defaults
(Elasticsearch 8 enables security by default, PostgreSQL 14 and
later default to scram-sha-256 verifiers, Redis 6 and later add
ACL users and TLS). Always verify the observed version defaults
instead of assuming either the old or the new posture.

The assessment covers five engines, because real environments mix them:

- **MySQL and MariaDB** — the default database of the web stack, frequently exposed, frequently running with a powerful `root` account and dangerous global privileges such as `FILE`, `SUPER`, and `GRANT OPTION`.
- **PostgreSQL** — powerful and generally secure by default, but its `pg_hba.conf` host rules, `superuser` accounts, extension ecosystem, and `COPY ... TO PROGRAM`-class features decide its real posture.
- **Microsoft SQL Server** — deeply integrated with Windows and Active Directory, with high-impact features such as `xp_cmdshell`, linked servers, CLR integration, and the `sysadmin` fixed server role.
- **MongoDB** — historically deployed without authentication, still found bound to all interfaces with no access control, and governed by a role model that is often reduced to a single all-powerful user.
- **Redis** — an in-memory store that was designed for trusted networks and is still placed on untrusted ones; unauthenticated access can mean full data access, file write through configuration commands, and in old versions, code execution paths.

At a glance, the engines differ in where their risk concentrates:

| Engine | Default port | Most common critical failure | Signature dangerous capability |
|---|---|---|---|
| MySQL / MariaDB | 3306 | Remote `root` or anonymous access; application accounts with global privileges | `FILE` privilege — reading and writing host files from SQL |
| PostgreSQL | 5432 | `pg_hba.conf` trust rules or overly broad host ranges | Superuser server-side `COPY` and untrusted-language extensions reaching the host |
| Microsoft SQL Server | 1433 | `sa` enabled with a weak password; sprawling `sysadmin` membership | `xp_cmdshell` and SQL Agent jobs executing operating system commands |
| MongoDB | 27017 | Authentication disabled on a network-bound instance | Full unauthenticated read/write of every database on the server |
| Redis | 6379 | No authentication, protected mode off, bound to all interfaces | `CONFIG` and persistence commands turning data access into file write |

The method is read-only first and proof-based throughout. Findings are demonstrated with the smallest possible evidence: a version banner, an account list, a privilege listing, a harmless read of a test value planted for the assessment, or a configuration value read back. The assessment never needs to extract real business data, modify production records, or execute operating system commands on a production host to prove that a dangerous capability exists — the privilege or setting that grants the capability is itself the evidence, confirmed in a lab clone when a live demonstration is genuinely required.

Results are reported as Evidence -> Finding -> Path: what was observed, what it means, and how an attacker would chain it — from an exposed port, through a weak account, to data access, file write, or host compromise. That chain, not a list of version numbers, is what lets an owner prioritise fixes.

## When to use
Use this skill when:

- A penetration test or security review scope explicitly includes one or more database systems or the segments that host them.
- A new database is being deployed and needs a pre-production hardening review against a known baseline.
- An organisation suspects database exposure — for example after a cloud migration, a firewall change, or a network re-segmentation — and needs the actual reachable surface measured.
- A compliance programme (payment card, health, financial, or internal policy) requires evidence about database authentication, encryption, privilege, and audit configuration.
- An incident investigation needs to establish what access was possible: which accounts existed, what they could do, and what the logs can and cannot prove.
- A vulnerability scan reports database findings and someone must validate which are real, reachable, and exploitable in context rather than theoretical.
- An application review finds SQL injection or a leaked connection string, and the follow-on question is what that database access actually reaches.
- A merger, acquisition, or inherited environment needs its database estate inventoried and risk-ranked quickly.

Do not use this skill when:

- There is no written authorization naming the database systems, hosts, or segments in scope.
- The task is ordinary database administration, performance tuning, schema design, or query optimisation with no security question attached.
- The database belongs to a third party — a SaaS provider, a hosting customer, another tenant — and is not named in the authorization. Shared hosting and managed services limit testing to the customer-controlled layer the provider permits.
- The only way to test would be destructive: dropping objects, locking accounts with password guessing against production, or filling disks with log or backup tests. Find the read-only proof instead, or test in a clone.
- The request is to extract, copy, or exfiltrate real data. That is never an assessment activity under this skill; planted test records prove access paths.

## Authorization & scope
> [!CAUTION]
> **Authorization gate.** Record target, scope, and permission BEFORE any active step. No port probe, login attempt, or configuration read begins until this section is completed in the engagement notes.

Record all of the following:

- Engagement identifier and the written permission source: contract, statement of work, ticket, or owner approval, with date and approver name or role.
- Target inventory: for each database — engine and version (if known), host or endpoint, port, instance or service name, environment (production, staging, development, lab), and the business owner.
- Network vantage points: from where testing will be performed — external, internal user segment, server segment, and the database segment itself. Exposure results differ per vantage point and must be labelled with one.
- Accounts provided: any credentials issued for the assessment, who issued them, their intended privilege level, and whether credential testing (default and weak password checks) is permitted, against which accounts, and with what attempt limits and lockout precautions.
- Allowed actions: read-only enumeration, configuration review, privilege listing, test-record creation in an agreed test schema or database, controlled demonstration in a lab clone.
- Forbidden actions: modifying or deleting real data, changing production accounts or passwords, enabling dangerous features on production systems to "prove" them, denial of service, and extracting real records beyond the minimum agreed sample — which should normally be zero.
- Data handling: assessment output will itself be sensitive (account lists, privilege maps, connection details). Record where it is stored, who may see it, and when it is destroyed.
- Maintenance window and emergency contact: who can halt testing, and the database owner's escalation path if a fragile system reacts badly to even read-only load.
- Managed-service boundary: for cloud-hosted databases, which layers the provider owns, which the customer owns, and which tests the provider's policy allows.

Scope rules:

- An open database port discovered on a host outside the inventory is reported, not probed further, until scope is amended in writing.
- Credential testing stops at the agreed attempt ceiling and never targets accounts the owner has marked as lockout-sensitive, such as service accounts wired to production applications.
- If enumeration reveals data suggesting a prior compromise — unknown accounts, unexpected jobs or triggers, unfamiliar linked servers — pause assessment work, preserve the evidence, and notify the engagement lead and owner. Incident response outranks assessment.

## Workflow

```mermaid
flowchart LR
    A["1 · Inventory and discovery"] --> B["2 · Exposure and network review"] --> C["3 · Authentication review"] --> D["4 · Authorization and privilege review"] --> E["5 · Configuration review"] --> F["6 · Audit, logging, and monitoring review"] --> G["7 · Controlled validation"] --> H["8 · Reporting and retest"]
```

> [!WARNING]
> Work the phases in order for each engine in scope. Later phases assume the inventory and access established earlier; skipping ahead produces findings nobody can reproduce.

### Phase 1 — Inventory and discovery
1. Build the target list from the scope record, configuration management data, and owner interviews. Note every claimed instance.
2. Sweep the in-scope segments for database listeners using the standard ports in the Tooling tables plus owner-documented custom ports.
3. Record every responding service: host, port, engine fingerprint, and version where the service volunteers it.
4. Reconcile discovered services against the claimed inventory. Unregistered, forgotten, and shadow instances are findings in themselves — they are unpatched, unmonitored, and unowned.
5. Identify replicas, cluster members, listeners on secondary interfaces, and cloud endpoints that mirror the primary; each is a separate exposure surface.

### Phase 2 — Exposure and network review
1. For each instance, test reachability from every in-scope vantage point: external, user segment, server segment, database segment, and any guest or partner network.
2. Record whether the listener binds to localhost, a specific interface, or all interfaces, and whether a host firewall restricts it independently of network firewalls.
3. Determine whether connections are encrypted: is TLS offered, required, or unavailable; are certificates valid and issued by a trusted authority, or self-signed and unverified by clients?
4. Check for companion exposure on the same host: administration interfaces, web consoles, monitoring endpoints, backup agents, and file shares that reveal database files or backups.
5. Review cloud security groups, network ACLs, and firewall rules for the database ports, and flag any rule broader than the documented application sources.

### Phase 3 — Authentication review
1. Determine whether authentication is enabled at all. An unauthenticated MongoDB or Redis instance, or a MySQL/PostgreSQL service accepting trust-based local rules from remote hosts, is a critical finding proven by a single harmless read of a test key or version value.
2. Test agreed default and vendor-known accounts only within the credential-testing limits recorded in scope.
3. List all accounts: name, source-host restrictions, authentication plugin or method, password age or expiry policy where visible, and last-used evidence where the engine records it.
4. Flag shared accounts used by multiple applications or people, accounts named after departed staff, test and temporary accounts that were never removed, and accounts with no password where the engine permits that state.
5. Review how applications authenticate: connection strings in configuration files, secrets in environment variables or code, and whether application accounts are unique per application or one shared account serves everything.

### Phase 4 — Authorization and privilege review
1. For every account, list its effective privileges, roles, and memberships, including privileges inherited through roles and groups.
2. Identify administrative accounts: MySQL `root` and holders of `SUPER` or `ALL PRIVILEGES`, PostgreSQL superusers, SQL Server `sysadmin` members, MongoDB `root` role holders, and Redis instances where the single password grants everything.
3. Compare application accounts against least privilege: an account that only reads two tables should not hold write, DDL, grant, file, or server-level rights.
4. Review dangerous privilege grants specifically: file read/write, user creation and grant options, replication and backup rights, extension or assembly loading, and any path from SQL rights to operating system capability.
5. Check separation of duties: are the accounts that administer the server the same accounts applications connect with, and can a database administrator also erase the audit trail of their own actions?

### Phase 5 — Configuration review
1. Collect the engine's effective configuration: configuration files, dynamic settings read back from the running server, and cloud parameter groups where applicable.
2. Work the engine checklist in the Techniques section line by line; record each item as compliant, non-compliant, or not applicable, with the observed value as evidence.
3. Review enabled features that expand the attack surface: remote administration, external procedure execution, ad hoc distributed queries, CLR or extension loading, scripting languages, and HTTP or mail features inside the database.
4. Review error handling and information leakage: verbose errors to clients, query and error logs readable by low-privilege users, and logs that record credentials or sensitive values.
5. Review backup configuration: where backups land, who can read them, whether they are encrypted, and whether the backup path is itself an easier target than the database.

### Phase 6 — Audit, logging, and monitoring review
1. Determine what is logged: connections, failed logins, privilege changes, DDL, administrative actions, and — where policy requires — reads of sensitive tables.
2. Determine where logs go, how long they are kept, who can read or alter them, and whether they leave the host to a central system the database administrator cannot reach.
3. Test the pipeline with an agreed harmless event: one failed login from the test account, then confirm the event appears in the expected log and, where claimed, in central monitoring.
4. Check alerting on the events that matter: repeated failed logins, new account creation, privilege grants, audit being disabled, and connections from unusual sources.

### Phase 7 — Controlled validation
1. Select the small number of high-impact findings that genuinely need demonstration beyond configuration evidence.
2. Demonstrate in a lab clone wherever possible. On production, demonstrate only with planted test records, in the agreed test schema, inside the agreed window.
3. Typical safe validations: reading the planted record with an over-privileged application account, connecting from a segment that should be blocked, or showing that a disabled audit setting records nothing for the test event.
4. Never validate by extracting real data, executing host commands on production, or writing files outside the agreed test location.

### Worked walkthrough - exposed PostgreSQL instance, end to end
A composite walkthrough using only the phases above; values are
illustrative and every demonstration uses planted test records.
| Step | Action | Evidence captured |
|---|---|---|
| 1 | Reconcile discovery against inventory | Host and port found; instance absent from inventory |
| 2 | Test reachability from user segment and server segment | Connect succeeds from both; labelled per vantage point |
| 3 | Read TLS posture with a clear-text and a TLS attempt | TLS offered, not required; self-signed certificate |
| 4 | Review host rules from the server side | Broad CIDR entry with password auth; no trust entries |
| 5 | List roles and superuser attributes | Bootstrap superuser plus two unexpected superusers |
| 6 | List effective privileges for the application role | Application role holds superuser: least privilege fails |
| 7 | Check dangerous capability set | Server-side COPY and program execution reachable by that role |
| 8 | Check logging settings and fire the test event | log_connections off; failed login leaves no record |
| 9 | Review backups for the instance | Nightly dump in a broadly readable share, unencrypted |
| 10 | Write the chain as Evidence, Finding, Path | User segment reachability plus superuser application role plus no audit |
Lessons the walkthrough enforces:
- No single step is the finding; the chain is the finding.
- The capability (step 7) was proven by privilege listing,
  not by executing a host command on production.
- The audit gap (step 8) converts a bad configuration into an
  un-investigable one, which is why it is reported separately.
### Phase 8 — Reporting and retest
1. Write findings as Evidence -> Finding -> Path (see Evidence & reporting).
2. Prioritise by chain position: an exposed, unauthenticated instance outranks a hardening nit on an unreachable one.
3. Agree remediation owners and dates with the database and platform teams.
4. Retest fixed items with the same vantage points and accounts as the original test, and record the new observed values.
5. Destroy assessment extracts, account listings, and any test records per the data-handling record, and confirm destruction in the close-out note.

## Techniques
The tables below are the working checklists. Every row is a check to perform and record; "evidence" is the value, listing, or response that proves the result.

### Cross-engine exposure checks

| Check | How to verify | Risk when it fails | Evidence to record |
|---|---|---|---|
| Listener reachable from untrusted segment | Connect from each vantage point in scope | The database becomes an internet- or user-facing service, attackable directly | Source segment, host, port, success/failure per segment |
| Binding to all interfaces | Read the engine's bind/listen setting and confirm with connections to secondary addresses | Forgotten interfaces (backup, management, cloud metadata-adjacent) expose the service | Configuration value plus connection results per interface |
| TLS not required | Connect without TLS and with an invalid certificate; read the engine's TLS settings | Credentials and data cross the network in clear text or are interceptable | Setting values, handshake results |
| Version disclosure | Read the banner and version response an unauthenticated client receives | Attackers select exact exploits for the disclosed version | Banner text, version string |
| Companion services exposed | Enumerate the host's other listeners and consoles | A weak monitoring or admin console bypasses strong database controls | Port list, console names, authentication state |
| Unregistered instance | Compare discovery results with the inventory | No patching, no monitoring, no owner | Host, port, engine, "not in inventory" note |

### MySQL / MariaDB checks

| Check | What to look for | Why it matters |
|---|---|---|
| `root` remote login | Accounts list shows `root` with a non-localhost host entry, or root connects remotely | Full server control from the network with one credential |
| Anonymous users | Empty-user entries in the account list | Unauthenticated access paths left from installation |
| `FILE` privilege | Holders beyond administrators | Reading and writing operating system files from SQL: configuration files, web roots, credential files |
| `SUPER` / `ALL PRIVILEGES` on application accounts | Global privilege grants to accounts that serve applications | SQL injection in the application becomes server administration |
| `GRANT OPTION` spread | Non-administrative accounts able to grant privileges | Privilege escalation inside the database, hard to audit after the fact |
| `local_infile` enabled | Setting read back as on | Client-side file reading abused by rogue servers and some application flaws |
| `secure_file_priv` unset | Setting empty or pointing at a broad directory | File write primitives land wherever the server process can write |
| General query log to table/file readable broadly | Log destination and permissions | Logs accumulate credentials, tokens, and sensitive query values |
| Test database present | The default `test` database exists with broad access | A forgotten, weakly controlled writable space on a production server |
| TLS and `REQUIRE_SSL` | Accounts not flagged to require SSL; server TLS settings off | Clear-text credentials and data on the wire |
| UDF / plugin directory writable | Plugin path permissions and installed plugins list | User-defined function loading is a known path from SQL to code execution |

### PostgreSQL checks

| Check | What to look for | Why it matters |
|---|---|---|
| `pg_hba.conf` trust rules | Any `trust` method, especially for non-local or broad CIDR entries | No password at all for matching connections |
| `pg_hba.conf` broad CIDR with password auth | `0.0.0.0/0` or wide ranges with `md5`/`scram-sha-256` | The whole network may attempt logins; strength rests entirely on passwords |
| `listen_addresses = '*'` | Setting read back from the running server | Combined with permissive host rules, the database is network-facing everywhere |
| Superuser count | Accounts with the superuser attribute beyond the bootstrap account | Superusers bypass all internal permission checks and can reach the host through server features |
| `postgres` account password state | Default administrative account with a weak, known, or shared password | The most guessed account on the engine |
| Dangerous extensions installed | `plpythonu`, `plperlu`, file and HTTP extensions, `pg_cron` in unexpected databases | Untrusted-language and external-access extensions turn SQL access into host-level capability |
| `COPY` to file/program rights | Who can use server-side `COPY` — effectively superusers, but verify no role grants widen it | File read/write and, in modern versions, program execution from SQL |
| Row security and default privileges | Schemas relying on defaults that grant broad access to `PUBLIC` | New objects silently become readable by every account |
| Logging configuration | `log_connections`, `log_disconnections`, statement logging settings | Without connection logging, brute force and misuse leave no trail |
| `password_encryption` | Set to the current strong hashing method, not a legacy one | Stored verifier strength decides offline cracking cost after any leak |

### Microsoft SQL Server checks

| Check | What to look for | Why it matters |
|---|---|---|
| `sysadmin` membership | Logins in the fixed server role beyond named administrators | `sysadmin` is total: data, configuration, and paths to host commands |
| `sa` account state | Enabled, weak or shared password, or used by applications | The most attacked login on the engine; should be disabled or uniquely held where possible |
| Mixed mode authentication | Server authentication enabled where Windows-only was intended | SQL logins bypass domain password policy and lockout unless separately configured |
| `xp_cmdshell` | Feature enabled, and who may execute it | Direct operating system command execution as the service account |
| CLR integration and unsafe assemblies | `clr enabled` on, assemblies marked unsafe/external access | Code execution inside the server process |
| Linked servers | Configured links, their security context, and stored credentials | A low-value server becomes a bridge into high-value ones, often with stored privileged credentials |
| Ad hoc distributed queries | Feature enabled | `OPENROWSET`-style access to external data sources from any query context |
| SQL Server Agent jobs | Job owners, steps running operating system commands or scripts, and who can create jobs | Scheduled, persistent code execution owned by powerful accounts |
| Service account privilege | The Windows account running the engine is a local or domain administrator | Database compromise becomes host or domain compromise without further escalation |
| Audit specification | Server and database audit specifications present, enabled, and writing somewhere protected | Without them, administrative misuse is invisible |
| Default trace and error log access | Who can read logs that capture queries and login events | Logs leak both data and the evidence trail itself |

### MongoDB checks

| Check | What to look for | Why it matters |
|---|---|---|
| Authentication disabled | Connecting without credentials succeeds; authorization setting off | The classic internet-exposed MongoDB failure: full read/write for anyone who connects |
| Binding | `bindIp` includes all interfaces or the instance sits behind a permissive security group | Network reachability turns any authentication weakness into remote compromise |
| Single all-powerful user pattern | Every application connects as a `root`-role user | Application compromise equals full cluster control, including user creation |
| Built-in role over-assignment | Applications holding `readWriteAnyDatabase` or `dbAdminAnyDatabase` instead of database-scoped roles | Lateral movement between databases on the same cluster |
| JavaScript / scripting features | Server-side scripting settings in older deployments | Historical path from data access to code execution |
| HTTP / REST interfaces | Legacy web interfaces enabled on old versions | A second, weaker access path beside the wire protocol |
| Audit logging | Available and enabled (edition-dependent), with a protected destination | Community deployments often have no usable audit trail at all |
| TLS | `net.tls` mode — disabled, allowed, or required | "Allowed" still permits clear-text connections from misconfigured clients |
| Backup exposure | Snapshot and dump directories shared, published, or in world-readable storage | The backup is the database, without the database's controls |

### Redis checks

| Check | What to look for | Why it matters |
|---|---|---|
| No password / no ACL | Connecting without `AUTH` succeeds and commands run | Unauthenticated full data access — and historically much worse (below) |
| Protected mode off with broad binding | `protected-mode no` plus binding to external interfaces | The exact combination behind mass internet exploitation of Redis |
| Dangerous commands available | `CONFIG`, `DEBUG`, `FLUSHALL`, `EVAL`, `MODULE`, replication commands usable by the application identity | `CONFIG SET` plus save commands historically gave file write; module loading gives code execution on versions that support it |
| ACL granularity (modern versions) | Users defined with least-privilege command and key patterns, or one default user with everything | ACLs exist precisely to stop the application identity from administering the server |
| Persistence to writable paths | RDB/AOF directory settings and the service account's write permissions | File-write impact is decided by where the process can write |
| TLS and client authentication | TLS port configured, required, and certificate verification enforced | A cache full of session tokens in clear text is a credential store |
| Data sensitivity reality check | What applications actually store: sessions, tokens, reset links, cached personal data | "It is only a cache" routinely understates the real data at risk |
| Replication exposure | Replica endpoints and replication credentials as exposed as the primary | Secondaries are configured last and forgotten first |

### Privilege-chain patterns to test explicitly

| Starting point | Chain to verify | End state |
|---|---|---|
| Network reachability only | Exposed listener -> default or weak account -> data read | Confidentiality failure without any application flaw |
| Application SQL injection | Application account -> excessive privileges -> file read or second database | One web flaw becomes estate-wide data access |
| Any low-privilege login | Grant options or role membership -> self-granted administration | Insider or compromised-account escalation |
| Database administration | File write, command features, or agent jobs -> host execution | Data-tier compromise becomes host compromise |
| One server | Linked servers, replication, or backup access -> second server | Lateral movement entirely inside the data tier |
| Backup access only | Readable unencrypted backup -> offline credential and data extraction | The softest copy of the data decides the real security |

### Cloud-managed and containerised databases

| Check | What to look for | Why it matters |
|---|---|---|
| Public endpoint enabled | The managed instance has a public address or an allow-list containing broad ranges | The provider's convenience toggle quietly recreates internet exposure |
| Parameter group drift | Cloud parameter groups differ from the on-premises baseline (TLS, logging, feature switches) | Managed does not mean hardened; defaults differ per provider and drift per deployment |
| Provider-level administrators | Cloud accounts and roles that can reset the master password, restore snapshots, or disable logging | Control of the database may sit with cloud identities the database team never reviews |
| Snapshot and backup sharing | Snapshots shared with other accounts or made public; cross-region copies unaccounted for | A shared snapshot is a full data copy outside every database control |
| Container image databases | Databases running in containers with published ports, default environment-variable passwords, and data on shared volumes | Development convenience images reach production networks with development credentials |
| Infrastructure-as-code secrets | Connection strings and master passwords in repositories, state files, or CI variables | The deployment pipeline becomes the easiest place to steal the keys |

### Version, patch, and support status

For every instance, record the exact version and assess it explicitly:

| Question | How to answer it |
|---|---|
| Is the version within vendor support? | Compare the observed version against the vendor's published lifecycle for that engine |
| Are there known, remotely exploitable vulnerabilities for this exact version? | Check the vendor's security advisories and the CVE record for the observed version, and note exploit availability in general terms |
| Is the patch gap explained by a compensating control? | An old version reachable only from a hardened segment with strong authentication is a different finding from the same version exposed — state which |
| Do replicas and secondaries match the primary's version? | Version skew between cluster members is common and hides the weakest member from version-only reviews |
| Is there a working upgrade path? | Note end-of-life engines with no in-place upgrade route; the remediation is a migration project and should be reported as one, with interim controls |

### Authentication and authorization model per engine
| Engine | Authentication model | Authorization model | Assessor focus |
|---|---|---|---|
| MySQL / MariaDB | Accounts are user plus host pairs; pluggable authentication plugins (native password, caching_sha2_password in MySQL 8, PAM, LDAP in enterprise builds) | Global, database, table, column and routine privileges; roles exist (MySQL 8, MariaDB 10.0.5 and later) but legacy grants are direct | Host part of every account; plugin per account; roles actually activated at login |
| PostgreSQL | pg_hba.conf decides method per source: trust, reject, md5, scram-sha-256, peer, ident, cert, GSSAPI, LDAP, RADIUS | Roles are both users and groups (LOGIN attribute separates them); privileges on objects plus role attributes (SUPERUSER, CREATEDB, CREATEROLE, REPLICATION, BYPASSRLS) | First matching hba line wins; role attribute sprawl; PUBLIC grants and default privileges |
| Microsoft SQL Server | Windows authentication (integrated) versus SQL logins (mixed mode); contained database users; Entra ID principals on Azure SQL | Fixed and user-defined server roles, database roles, securable permissions; sysadmin bypasses permission checks | Mixed-mode necessity; sysadmin membership; contained users that survive instance moves |
| MongoDB | SCRAM (SCRAM-SHA-1, SCRAM-SHA-256), X.509 certificates, LDAP and Kerberos in Enterprise and Atlas; localhost exception allows first-user creation on a fresh instance | Role-based access control: built-in and user-defined roles scoped to databases; resource and action model | Authorization actually enabled; localhost exception already consumed; role scope per application |
| Redis | Pre-6: single requirepass password (or none). Redis 6 and later: ACL users with passwords, key patterns, command and channel rules; TLS client certificates as an additional layer | No roles in the relational sense: the ACL rule set IS the authorization; the default user historically holds all commands on all keys | Default user restrictions; per-application ACL users; dangerous-command rules |
| Elasticsearch | 7.x and earlier: security off unless X-Pack security enabled. 8.x: security on by default, native and file realms, API keys, tokens, SAML and OIDC in licensed tiers | Role-based: cluster privileges, index privileges and document and field level security in licensed tiers | Version decides the default; anonymous access setting; API key scope and expiry |
| Cassandra | Default AllowAllAuthenticator (no authentication) versus PasswordAuthenticator; internal or LDAP-backed authentication in DataStax variants | CassandraAuthorizer with roles and permissions per keyspace and table; superuser role concept | Authenticator and authorizer settings together; default cassandra superuser password rotated |

### Privilege-escalation chains per engine (documented)
Each chain names the documented privilege or feature that carries
it. Verify the privilege; do not execute the end state on production.
| Engine | Starting privilege or feature | Documented escalation path | End state |
|---|---|---|---|
| MySQL / MariaDB | FILE privilege | LOAD_FILE reads host files; SELECT INTO OUTFILE and LOAD DATA write host files, bounded by secure_file_priv | Host file read and write as the service account |
| MySQL / MariaDB | SUPER plus a writable plugin directory | User-defined function (UDF) library loading executes native code in the server process | Code execution as the service account |
| MySQL / MariaDB | GRANT OPTION or CREATE USER held broadly | Grant held privileges onward or create a new administrative account | Self-propagating administration |
| PostgreSQL | Superuser, or membership in pg_execute_server_program | COPY TO and FROM PROGRAM executes a host command (PostgreSQL 9.3 and later); pg_read_server_files and pg_write_server_files roles widen file access | Host command execution and file access as the OS user running PostgreSQL |
| PostgreSQL | Superuser, or an untrusted procedural language (plpythonu, plperlu class) | Untrusted languages run host-level code by design and require superuser to create functions | Host code execution from SQL |
| PostgreSQL | CREATEROLE without SUPERUSER | Role attribute and membership management can still concentrate power (granting powerful roles, altering logins) in pre-15 behaviour; PostgreSQL 15 and later tightened CREATEROLE semantics | Privilege concentration short of formal superuser |
| MSSQL | sysadmin | xp_cmdshell (when enabled, or enabled by sysadmin via sp_configure) runs OS commands as the service account or a configured proxy account | Host command execution |
| MSSQL | sysadmin or ALTER SETTINGS plus feature control | CLR integration with UNSAFE assemblies, Ole Automation procedures, ad hoc distributed queries each reopen a host or network path | Code execution or external data access |
| MSSQL | CONTROL SERVER or a privileged linked-server context | Linked servers execute queries on the remote instance under the mapped context, often a stored privileged login | Lateral movement inside the data tier |
| MSSQL | db_owner in a database owned by a sysadmin login | Ownership chaining and TRUSTWORTHY databases can carry database-level code into server-level effect | Server-level privilege from database-level rights |
| MongoDB | root role, or userAdminAnyDatabase | Create users and grant roles, including creating a new root-equivalent user | Full cluster administration and persistence |
| MongoDB | readWriteAnyDatabase plus server-side JavaScript where enabled | Historical $where and related JavaScript evaluation paths; modern versions restrict or disable scripting | Data-tier code evaluation (version-dependent; verify, do not assume) |
| Redis | Unrestricted default user (CONFIG available) | CONFIG SET dir plus CONFIG SET dbfilename plus a save command redirects persistence to an attacker-chosen file (the historically documented file-write chain) | File write as the Redis service account |
| Redis | MODULE command available | MODULE LOAD loads a native shared library into the server process (Redis 4 and later module system) | Code execution in the server process |
| Redis | Replication commands available to a low-trust client | Replica attachment to an attacker server can deliver module payloads in documented exploitation patterns | Code execution (version and configuration dependent) |
| Elasticsearch | Unauthenticated access (7.x defaults) or an over-privileged API key | Full index read, write and delete over the REST API; snapshot APIs reach configured repositories | Estate-wide data access and destruction |
| Cassandra | Default superuser cassandra unchanged, or AllowAllAuthenticator | Full CQL access, role creation and keyspace control with no exploit step | Full cluster data access and persistence |

### Network exposure and TLS posture per engine
| Engine | Listener controls | TLS posture to verify | Common failure |
|---|---|---|---|
| MySQL / MariaDB | bind_address, skip_networking, per-account host restrictions | require_secure_transport, per-account REQUIRE SSL and REQUIRE X509, TLS version floors | TLS available but no account requires it |
| PostgreSQL | listen_addresses, pg_hba.conf host versus hostssl versus hostnossl lines | ssl setting on the server, sslmode on clients (prefer falls back; verify-full is the verifying mode) | host lines silently permit clear text beside hostssl lines |
| MSSQL | Network configuration per instance, force-encryption flag, certificate selection | ForceEncryption on the server plus TrustServerCertificate off on clients | Server forces nothing and clients trust any certificate |
| MongoDB | net.bindIp, net.bindIpAll, security.transitionToAuth during rollouts | net.tls.mode: disabled, allowTLS, preferTLS, requireTLS; cluster and client verification | allowTLS or preferTLS recorded as if it were required |
| Redis | bind directives, protected-mode, port versus tls-port | TLS port configured (Redis 6 and later), client certificate authentication, ACL over TLS only | Protected mode relied on as a substitute for authentication |
| Elasticsearch | network.host, http.port (9200), transport port (9300) | xpack.security.http.ssl and transport.ssl enabled with verification mode | Transport layer encrypted, HTTP layer plain (or the reverse) |
| Cassandra | listen_address, rpc_address, native transport port 9042, inter-node 7000 and 7001, JMX 7199 | client_encryption_options and server_encryption_options (separately optional) | CQL encrypted, inter-node plain; JMX exposed without authentication |
Exposure rules that apply to every engine:
- Record reachability per vantage point and per interface;
  a cluster port (transport, gossip, bus, Sentinel) is exposure
  surface exactly as much as the client port.
- A cloud security group or firewall rule is a second control,
  not a substitute for the listener binding; review both.
- Version disclosure is part of exposure: banners, error pages
  and unauthenticated version endpoints all count.

### Audit logging per engine
| Engine | Mechanism | Default reality | What to verify |
|---|---|---|---|
| MySQL / MariaDB | MySQL Enterprise Audit (audit_log plugin, Enterprise Edition); MariaDB Audit Plugin; general and error logs are not audit trails | Enterprise Audit not installed by default; community builds often have no real audit trail | Plugin installed and active, policy covers connects and privileged statements, log destination protected |
| PostgreSQL | Core logging (log_connections, log_disconnections, log_statement, log_min_duration_statement) plus the pgAudit extension | log_statement defaults to none; pgAudit logs nothing until pgaudit.log is configured; superusers cannot be reliably audited by pgAudit per its documentation | pgAudit classes configured (ROLE, DDL, READ, WRITE as policy requires), logs shipped off the host quickly |
| MSSQL | SQL Server Audit: server audit plus server and database audit specifications from action groups; Azure SQL auditing to storage or Log Analytics | Audits are created in a disabled state and must be enabled | FAILED_LOGIN_GROUP, SERVER_ROLE_MEMBER_CHANGE_GROUP, DATABASE_PERMISSION_CHANGE_GROUP and AUDIT_CHANGE_GROUP covered; destination outside DBA control |
| MongoDB | Auditing in Enterprise Advanced and Atlas; Community has no built-in audit trail | Off until a destination is configured; CRUD auditing needs auditAuthorizationSuccess | authenticate, createUser and DDL events captured; destination and format recorded |
| Redis | No general audit log in open-source Redis; ACL LOG records rejected commands and authentication events (Redis 6 and later) | ACL LOG is bounded and local; most estates have effectively no audit trail | Compensating controls: command restrictions, network logs, managed-service audit features where used |
| Elasticsearch | X-Pack audit logging (licensed tiers), xpack.security.audit.enabled | Audit disabled by default even where licensed | Authentication success and failure, access-granted and denied events emitted to a protected destination |
| Cassandra | Native audit logging (Cassandra 4.0 and later, auditlog via Full Query Logging lineage and the audit subsystem); DataStax enterprise audit | Disabled by default; configuration in cassandra.yaml and audit configuration files | Login and DDL events captured; binlog-style audit files protected and shipped |
Audit validation rule (all engines): configuration is a claim,
not a result. Fire the agreed failed-login test event and prove
it appears in the local log and in central monitoring, or report
audit as non-functional for that instance.

### Backup and encryption posture per engine
| Area | Check | Engine notes |
|---|---|---|
| Encryption at rest | Mechanism, key owner, rotation | PostgreSQL has no built-in TDE: protection comes from filesystem, volume or managed-service encryption. MySQL InnoDB tablespace encryption and MongoDB encrypted storage engine (Enterprise) encrypt at the engine layer. MSSQL offers TDE and Always Encrypted for column-level protection. Redis open-source has no at-rest encryption: volume encryption is the control |
| Encryption in transit | Required versus optional, verification | See the TLS table above; a backup or replication stream is also transit and must be encrypted |
| Backup location and access | Who can read backups and snapshots | A readable backup bypasses every live control, including audit: backups rarely log reads |
| Backup encryption | Encrypted with which key, stored where | Snapshot sharing and cross-account copies in cloud estates are unencrypted-copy risks |
| Restore testing | Last successful restore, to what environment | An unrestorable backup is an availability finding; a restore into a weak environment is a confidentiality finding |
| Retention and destruction | Retention period, destruction proof | Assessment extracts follow the same rule as backups: encrypted, access-controlled, destroyed on schedule |
| Replication copies | Replica encryption and authentication match the primary | Replicas configured last and forgotten first; verify version, TLS and accounts on every member |

### Cloud-managed variants - review points
Managed services move the operating system and patching layer to
the provider; they do not move identity, network, configuration
or data responsibility. The shared-responsibility boundary is
the first review artefact for every managed instance.
| Service family | Provider owns | Customer still owns (review these) |
|---|---|---|
| Amazon RDS and Aurora (MySQL, PostgreSQL, MariaDB, MSSQL, Oracle engines) | Host, OS, engine patching orchestration, failover machinery | Public accessibility flag, security groups, parameter groups (the managed equivalent of configuration files), option groups, master and IAM database authentication, snapshot sharing and public snapshots, backup retention and encryption keys (KMS), RDS Proxy and log exports |
| Google Cloud SQL (MySQL, PostgreSQL, MSSQL) | Host, OS, patching, replication machinery | Authorized networks and public IP assignment, private IP (VPC) choice, flags (the parameter equivalent), SSL enforcement and client certificates, IAM database authentication, backup and export destinations (Cloud Storage buckets are a common soft copy) |
| Azure SQL Database and Managed Instance; Azure Database for PostgreSQL and MySQL | Platform, patching, high availability | Firewall rules and Private Endpoint choice, Entra ID versus SQL authentication, Transparent Data Encryption key source (service-managed versus customer-managed), auditing destination, minimum TLS version, public network access toggle |
| MongoDB Atlas | Cluster operations, patching, backup machinery | Network access list (IP allow-list breadth), database users and roles, LDAP and federated identity, encryption key source, audit configuration (tier-dependent), private networking (VPC peering, PrivateLink) versus public endpoints |
| Managed Redis (ElastiCache, Azure Cache, Memorystore class) | Engine operations and failover | AUTH token and ACL or IAM authentication where offered, in-transit encryption toggle, subnet and security-group placement, snapshot and export access |
Managed-specific findings to test explicitly:
- Parameter group, flag set or configuration profile drift:
  managed defaults differ per provider and per engine version;
  diff them against the on-premises baseline item by item.
- Provider-level administrators: cloud IAM principals who can
  reset the master password, restore a snapshot to a new
  instance, disable logging or share a snapshot are database
  administrators in effect. Review them as such.
- Log export gaps: enabling engine logs is not the same as
  exporting them; verify the export destination and retention.
- Deletion protection and backup retention are security
  controls against destructive attacks, not only accidents.

### Containerised database risks
| Risk | How it appears | Review move |
|---|---|---|
| Published ports by default | Compose or Kubernetes manifests publishing 3306, 5432, 27017 or 6379 to the host or beyond | Read the manifest, not the intention; test reachability from outside the container network |
| Credentials in environment variables | MYSQL_ROOT_PASSWORD and POSTGRES_PASSWORD style variables in manifests, CI files and image history | Inventory variable sources; flag secrets in repositories and in image layers |
| Development images in production | Official quick-start images with default users, sample data and verbose logging reaching production networks | Compare image tags and initialisation scripts against the production inventory |
| Data on shared or anonymous volumes | Database files on volumes readable by other workloads or by the host user population | Record volume mounts and host permissions for data, backup and configuration paths |
| Initialisation scripts as code | Entrypoint script directories that create users and grants on first boot, never reviewed again | Review init scripts as privileged code; they define the real account baseline |
| Orchestrator secrets versus engine accounts | Kubernetes Secrets mounted broadly while engine accounts stay shared | Map which workloads can read the secret to which engine account it unlocks |
| Ephemeral instances escaping inventory | Short-lived test databases created by pipelines, still network-reachable | Reconcile discovery sweeps against pipeline-created instances explicitly |

### Version, patch and support-lifecycle verification
| Engine | Lifecycle source of truth | Verification move |
|---|---|---|
| MySQL | Oracle MySQL release and support lifecycle per series (5.7 reached end of support in October 2023; 8.0 and 8.4 LTS lines follow) | Record series and minor version; state support status with its date basis |
| MariaDB | MariaDB Foundation release lifecycle per series | Distinguish MariaDB from MySQL: same port and lineage, different lifecycle and features |
| PostgreSQL | PostgreSQL Global Development Group versioning policy: each major version supported for five years after release | Compute the end-of-life date from the major version release date; minor versions carry security fixes, so record the minor too |
| MSSQL | Microsoft product lifecycle per version and cumulative update level | Record version plus CU level; a supported version on an old CU is still a patch finding |
| MongoDB | MongoDB end-of-life dates per release series | Record series; rapid-release and LTS distinctions matter for Atlas versus self-managed |
| Redis | Redis release support per major version; note the Valkey fork lineage in estates that migrated | Record whether the binary is Redis or a fork; audit and ACL features differ by version line |
| Elasticsearch | Elastic end-of-life policy per major and minor version | The 7.x to 8.x security-default change makes version a security finding input, not trivia |
| Cassandra | Apache Cassandra release lifecycle per branch | Record branch; audit and authorizer features are branch-dependent |
Rules: never report a version as merely old. State supported or
unsupported, the known remotely exploitable issues for that exact
version in general terms, the compensating controls actually
observed, and whether an in-place upgrade path exists.

### CIS Benchmark mapping concepts
The Center for Internet Security (CIS) publishes consensus
Benchmarks for MySQL, MariaDB, PostgreSQL, Microsoft SQL Server,
MongoDB, Redis, Oracle and other engines, plus cloud foundations
benchmarks that cover managed database services. DISA STIGs
cover a similar set for regulated estates. Use one baseline per
engine and map findings to it; do not invent control numbers.
| Assessment domain in this skill | CIS Benchmark concept area | Mapping note |
|---|---|---|
| Exposure and binding | Network and listener configuration recommendations | Map the observed bind and firewall values, not the intent |
| Authentication | Password policy, default account and authentication-method recommendations | Benchmark levels (Level 1 baseline versus Level 2 defence-in-depth) explain severity context |
| Authorization and privilege | Privilege, role and dangerous-feature recommendations | A benchmark deviation plus reachability sets the chain severity |
| Configuration and surface area | Feature-disable recommendations (command execution, ad hoc queries, unused services) | Record benchmark recommendation title with the observed value |
| Audit and logging | Logging and auditing recommendations | Benchmarks assume logs are protected; verify the destination control separately |
| Encryption | Encryption in transit and at rest recommendations | Managed-service instances map partly to the cloud foundations benchmarks |
| Filesystem and OS posture | File permission and service-account recommendations | The engine benchmark and the OS benchmark meet here; cite both where relevant |
Mapping discipline:
- Cite the benchmark family, version and recommendation title;
  licensed benchmark text itself is not reproduced.
- Automated assessment tooling (CIS-CAT class) produces
  evidence, not verdicts: validate scanner output against the
  running server exactly as with any other scanner.
- A deviation accepted by a named owner with a compensating
  control is a recorded risk acceptance, not a pass.

### Elasticsearch and Cassandra orientation
Orientation only: enough to inventory, triage and route a full
review. Both engines follow the same five questions as the core
five; only the defaults and vocabulary differ.
| Item | Elasticsearch | Cassandra |
|---|---|---|
| Default ports | 9200 HTTP REST, 9300 transport | 9042 CQL native transport, 7000 inter-node (7001 TLS), 7199 JMX, 9160 legacy Thrift |
| Default authentication | Off in 7.x and earlier unless security enabled; on by default in 8.x | Off by default: AllowAllAuthenticator and AllowAllAuthorizer in stock configuration |
| Default credential trap | Built-in elastic superuser password set at install (8.x enrolment flow) | Seeded superuser cassandra with password cassandra until deliberately rotated |
| Authorization shape | Cluster and index privileges, roles, API keys | Roles and permissions per keyspace and table via CassandraAuthorizer |
| Signature exposure failure | Unauthenticated REST access: read, write and delete of every index, the pattern behind waves of wiped and ransomed open clusters | Unauthenticated CQL access: full keyspace read and write plus role creation once password auth is later enabled |
| First three checks | Security enabled?, network.host scope, anonymous access and API key inventory | Authenticator and authorizer settings, cassandra password rotated?, JMX exposure and authentication |
| Audit reality | Licensed-tier audit logging, off by default | Native audit in 4.0 and later, off by default |

### Adversary grounding
Documented adversary behaviour against databases, stated for
assessment prioritisation and detection. Entries reflect public
vendor reporting and the ATT&CK knowledge base in general terms;
no capability is asserted beyond documented behaviour.
| Behaviour class | Documented pattern | Assessment consequence |
|---|---|---|
| Mass exploitation of open document and cache stores | Internet-wide scanning repeatedly finds unauthenticated MongoDB, Elasticsearch and Redis instances; waves of deletion and ransom notes against open MongoDB and Elasticsearch estates are documented by multiple vendors | Any unauthenticated instance reachable from an untrusted network is Critical without further proof |
| Credential attacks on exposed relational services | Brute force and password spraying against exposed MySQL and MSSQL services, and mining and botnet campaigns abusing weak MSSQL sa credentials, are long-documented | Exposed plus weak administrative credential is treated as already contested, not theoretical |
| SQL injection chained to host execution | Documented chains use FILE (MySQL), COPY TO PROGRAM (PostgreSQL superuser) and xp_cmdshell (MSSQL sysadmin) to convert injection into host execution (ATT&CK T1190 and T1059 families in application context) | Application-account privilege review is part of injection impact, not a separate exercise |
| Backup and snapshot theft | Attackers target readable backups, exports and shared snapshots because they bypass live authentication and audit | Backup review is in the main workflow, never an appendix |
| Data-tier lateral movement | Linked servers (MSSQL), replication relationships and shared administrative credentials move an intruder between instances without touching application servers | Review trust links between instances as attack paths, with owners |
| Ransomware and extortion against data stores | Documented intrusions delete or encrypt databases and backups together, then extort on the only remaining copy | Deletion protection, backup isolation and restore proof are security findings, not operations trivia |
Assessor rules for adversary material:
- Use documented behaviour to order the work (exposure first,
  then authentication, then privilege), not to inflate findings.
- A behaviour being documented in the wild does not prove it
  happened here; compromise indicators trigger the incident
  pause in the scope section, not a bigger assessment report.


### Hardening verification drills (per instance, in order)
Run these drills after the checklist passes; they convert
recorded values into observed behaviour without touching
real data. Each drill uses only the assessment accounts and
the planted test record agreed in scope.
| Drill | Action | Pass condition |
|---|---|---|
| Clear-text refusal | Connect without TLS from the test host | Connection refused or upgraded; no clear-text session established |
| Wrong-host account | Connect with a host-scoped account from a non-matching host | Authentication fails and the failure is logged |
| Least-privilege write | Attempt a write outside the application role grant set using the planted schema only | Write denied; denial visible in logs where the engine supports it |
| Privilege-grant alarm | Grant a harmless test privilege to the test account, then revoke it | Grant and revoke both appear in the audit trail and in central monitoring |
| Audit shutdown alarm | Report the configured behaviour when auditing is stopped (review only on production) | An alert path exists and is owned by a named team |
| Backup read test | Attempt to read the latest backup with a non-backup identity | Access denied; backup access list matches the named owners |
| Replica parity spot-check | Repeat the account and TLS reads on one replica | Replica values match the primary or the drift is itself recorded as a finding |
| Restore smoke test | Restore the latest backup into the isolated test environment (where agreed) | Restore completes; planted record readable; environment destroyed afterwards |
Drill discipline:
- A drill that cannot be run safely on production is run in
  the lab clone and reported as clone-validated, never implied
  to be production-proven.
- Every drill result is recorded beside the checklist value it
  verifies, so the report shows claim and proof together.
- Failed drills outrank passed checklists: observed behaviour
  beats recorded configuration whenever the two disagree.

### Read-only evidence queries per engine (catalogue level)

Run only with the assessment account, record output verbatim, and adapt
names to the instance. These read catalogues; they change nothing.

MySQL / MariaDB — accounts, global privileges, and file settings:

```sql
SELECT User, Host, plugin FROM mysql.user;
SELECT User, Host, File_priv, Super_priv, Grant_priv
  FROM mysql.user WHERE File_priv='Y' OR Super_priv='Y' OR Grant_priv='Y';
SHOW VARIABLES LIKE 'secure_file_priv';
SHOW VARIABLES LIKE 'local_infile';
SHOW VARIABLES LIKE 'require_secure_transport';
SHOW GRANTS FOR '<app_user>'@'<app_host>';
```

PostgreSQL — role attributes, memberships, and host-rule posture:

```sql
SELECT rolname, rolsuper, rolcreaterole, rolcreatedb, rolreplication,
       rolbypassrls, rolcanlogin
  FROM pg_roles ORDER BY rolsuper DESC, rolname;
SELECT member.rolname AS member, granted.rolname AS granted_role
  FROM pg_auth_members m
  JOIN pg_roles member  ON member.oid  = m.member
  JOIN pg_roles granted ON granted.oid = m.roleid;
SHOW listen_addresses; SHOW ssl; SHOW password_encryption;
SELECT datname, usename, client_addr, ssl FROM pg_stat_ssl
  JOIN pg_stat_activity USING (pid);
```

The `pg_stat_ssl` join above reports whether current sessions actually
negotiated TLS, which is stronger evidence than the `ssl` setting alone:
a server can offer TLS while every application session connects plain.

Microsoft SQL Server — server-role membership and dangerous features:

```sql
SELECT r.name AS role_name, m.name AS member_name, m.type_desc
  FROM sys.server_role_members rm
  JOIN sys.server_principals r ON r.principal_id = rm.role_principal_id
  JOIN sys.server_principals m ON m.principal_id = rm.member_principal_id;
SELECT name, value_in_use FROM sys.configurations
  WHERE name IN ('xp_cmdshell','clr enabled',
                 'Ole Automation Procedures',
                 'Ad Hoc Distributed Queries','remote access');
SELECT name, is_disabled FROM sys.server_principals
  WHERE name = 'sa';
```

MongoDB — users, roles, and whether authorization is actually on
(run in `mongosh` against the `admin` database with a read account):

```javascript
db.runCommand({ connectionStatus: 1 })   // who this session authenticated as
db.getUsers()                            // users and their role assignments
db.adminCommand({ getCmdLineOpts: 1 })   // bind, auth and TLS as started
```

Redis — identity, ACL surface, and listener posture:

```text
INFO server
ACL WHOAMI
ACL LIST
CONFIG GET bind
CONFIG GET protected-mode
CONFIG GET port
CONFIG GET tls-port
CONFIG GET dir
CONFIG GET dbfilename
```

`CONFIG GET` requires the command to be available to the assessment
identity; if it is denied, that denial is itself evidence the ACL is
doing work, and the values are then read from configuration files or the
managed-service console instead. Never widen an ACL to make evidence
collection easier.

### Effective privilege computation

Direct grants understate power. Compute effective privilege before judging
any account:

1. Expand role and group membership transitively, including nested roles
   (PostgreSQL role membership, SQL Server server and database roles,
   MySQL roles that must be activated, MongoDB roles inherited through
   other roles).
2. Add PUBLIC or default grants: PostgreSQL `PUBLIC` privileges and
   default privileges, MySQL anonymous or wildcard-host accounts, Redis
   default-user rules, MongoDB roles scoped to `admin` that reach other
   databases.
3. Add ownership effects: object owners can usually grant on their own
   objects; SQL Server database owners and PostgreSQL object owners hold
   implicit rights no GRANT listing shows.
4. Add definer-rights execution: stored procedures, views, and functions
   that run with the creator's rights (MySQL `SQL SECURITY DEFINER`,
   PostgreSQL `SECURITY DEFINER` functions, SQL Server ownership chaining)
   lend the definer's privilege to every caller. Inventory them and check
   the definer's power and the function's input handling, including
   `search_path` pinning for PostgreSQL definer functions.
5. Add connection-pool masking: applications pooling through one account
   make per-user database audit impossible and turn any application flaw
   into that account's full privilege. Record which human or service each
   pooled session can be attributed to, if anyone.
6. Present the result as a per-account effective-privilege line in the
   report; "holds SELECT on two tables directly, inherits write on the
   schema through role X, executes definer function Y owned by a
   superuser" is the finding-grade statement.

### Row-level security, views, and masking — verify, do not assume

| Mechanism | What to verify | Common failure |
|---|---|---|
| PostgreSQL row-level security | RLS enabled *and* forced where owners must be bound (`FORCE ROW LEVEL SECURITY`); policies cover SELECT, INSERT, UPDATE, DELETE; bypass roles inventoried | Enabled but not forced, so the table owner (often the application account) bypasses every policy |
| SQL Server row-level security | Security predicates bound to tables, block predicates for writes, function schema protected from alteration | Filter predicate only: reads are scoped, writes can still place rows in another tenant |
| Views as a boundary | View owner rights, `WITH CHECK OPTION` where writes pass through, underlying table grants not also given directly | Direct table grant beside the view makes the view decorative |
| Dynamic data masking (SQL Server) and application masking | Who holds UNMASK; masking is presentation, not access control | Masked column treated as protected while the account can still query, filter, and infer the value |
| Column encryption (Always Encrypted, pgcrypto, application-level) | Key custody separate from database administrators; deterministic versus randomized mode understood | Keys stored in the same database the encryption was meant to protect against |
| Tokenization and format-preserving schemes | Vault access control and who can detokenize in bulk | Bulk detokenize available to the application account defeats the token store |

### Persistence and tamper indicators inside the database

Assessment sometimes uncovers signs of prior compromise. Look, record,
and escalate rather than cleaning up:

| Indicator | Where it hides |
|---|---|
| Unknown accounts or role grants | Account lists compared against the owner's expected roster |
| Unexpected scheduled jobs | SQL Server Agent jobs, `pg_cron` entries, MySQL events, MongoDB or Redis replication changes |
| Triggers and procedures nobody owns | Recently created triggers on credential or payment tables; definer-rights objects created by departed staff |
| Linked servers, foreign servers, replication to unknown hosts | Outbound data paths with stored credentials |
| Audit gaps | Audit disabled for a window, logs rotated early, `general_log` or statement logging switched off |
| Modified system objects | Startup procedures, extended procedures, or extensions installed outside change control |

Any one indicator pauses assessment work under the scope rule already
stated: preserve evidence, notify the lead and owner, and let incident
response decide what happens next.

### Availability and resource-exhaustion review

Confidentiality dominates database findings, but availability controls
decide whether one tenant or one query can deny the estate:

| Check | Evidence |
|---|---|
| Statement timeouts per role or account (PostgreSQL `statement_timeout`, MySQL `MAX_EXECUTION_TIME` or resource groups, SQL Server Resource Governor where edition allows) | Setting read back per application account, not only globally |
| Connection limits per account and in total | `CONNECTION LIMIT` / `MAX_USER_CONNECTIONS` values versus pool sizes |
| Expensive-query surface | Unbounded exports, missing pagination, and reporting queries running on the primary instead of a replica |
| Lock and transaction discipline | Long-running open transactions holding locks and preventing vacuum or purge |
| Storage quotas and growth alerts | Per-database or per-tenant quotas; alerting before disk-full, which is both outage and audit failure |
| Backup impact | Backups or snapshots that lock tables or saturate I/O during business hours without throttling |

### Migration, upgrade, and decommissioning review

| Moment | Security questions |
|---|---|
| Major-version upgrade | Do authentication plugins, password verifiers, and TLS defaults change under existing accounts; are deprecated features the estate relies on being removed or silently kept |
| Engine or cloud migration | Which accounts, grants, and definer objects are recreated by the migration tool, and with what privilege; do connection strings change everywhere or only in the obvious places |
| Replica promotion | Does the promoted replica carry the same accounts, TLS, audit, and parameter posture as the old primary, or the weaker posture replicas often drift to |
| Decommissioning | Are data files, backups, snapshots, and exports destroyed or retained under a named owner; are DNS names and firewall rules removed so a future tenant cannot inherit trust |
| Restore into a new environment | A restore for testing or analytics lands production data in a weaker environment; who approved it, when is it destroyed, and is it in the inventory |

### Detection engineering for the data tier

Assessment findings should leave detections behind. Minimum viable set,
expressed as events rather than product rules:

| Event | Why it matters | Source |
|---|---|---|
| New account created or privilege granted | Persistence and escalation both start here | Engine audit (role and grant action groups, pgAudit ROLE class, MongoDB createUser) |
| Authentication failures above baseline per account or source | Credential attack against exposed listeners | Connection and failed-login logging shipped off-host |
| Audit disabled, reconfigured, or log destination changed | The attacker preparing to act unseen | Audit-change events; alert on absence of expected log flow as well |
| Dangerous feature enabled (`xp_cmdshell`, CLR, extensions, `CONFIG` changes) | The step from data access to host capability | Configuration-change audit; periodic configuration read-back diffed against baseline |
| Bulk read or export shape (full-table scans of sensitive tables, backup taken outside schedule) | Exfiltration in progress | Statement audit where licensed, backup-job monitoring, egress volume from database hosts |
| Connection from a new source segment or geography | Stolen credential use | Connection logging with source address, alerted against the known application sources |
| Snapshot shared, copied cross-account, or made public | The soft copy leaving control | Cloud control-plane audit logs, reviewed as database events |

Configuration drift detection closes the loop: schedule a read-only
read-back of the settings this skill checks (listeners, TLS requirement,
dangerous features, administrative membership) and diff it against the
assessed baseline. A finding fixed once and drifted back is a process
failure the retest should name.

## Tooling
> [!TIP]
> Use the engine's own client and a small set of general tools. Native clients produce evidence in the format administrators recognise, which makes findings easier to confirm and retest.

### General and network tools

| Tool / facility | Use in this skill | Notes |
|---|---|---|
| Terminal (shell) | All client sessions, output capture, and hashing of exported evidence | Keep a transcript per target; timestamps and the exact commands run are part of the evidence |
| `nmap` (concept level) | Host discovery and port/service detection across in-scope segments for the standard database ports and documented custom ports | Service detection output fingerprints engines and versions; always scope scans to the authorized segments and rates agreed with operations |
| TCP connection test (`nc`, shell redirection, or platform equivalent) | Quick reachability checks per vantage point before full client connections | A refused, timed-out, and accepted connection are three different findings; record which |
| `openssl s_client` | Inspect TLS offered by database listeners that support it, and certificate validity | Record protocol versions, cipher, issuer, and expiry |
| Packet capture on the test host (where permitted) | Prove clear-text credentials or data on a test connection | Use only the assessment's own test account and planted values as the captured content |

### Standard database ports (discovery reference)

| Engine | Default port | Notes |
|---|---|---|
| MySQL / MariaDB | 3306 | Frequently also found on non-standard ports for "obscurity"; sweep documented custom ports too |
| PostgreSQL | 5432 | Multiple clusters on one host often use consecutive ports |
| Microsoft SQL Server | 1433 (TCP), 1434 (UDP browser service) | Named instances may use dynamic ports; the browser service itself is an information source |
| MongoDB | 27017 | Replica set members commonly on consecutive ports; sharded clusters add router ports |
| Redis | 6379 | Cluster mode adds a bus port 10000 higher; Sentinel uses its own port — all are exposure surface |

### Native database clients

| Client | Engine | Typical assessment use |
|---|---|---|
| `mysql` | MySQL / MariaDB | Account and grant listing (`SHOW GRANTS`), settings read-back (`SHOW VARIABLES`), TLS status |
| `psql` | PostgreSQL | Role and privilege listing (`\du`, catalog queries), host-rule review via server files and `pg_hba_file_rules`, settings via `SHOW` |
| `sqlcmd` | Microsoft SQL Server | Login and role queries against system catalog views, feature settings via `sp_configure`, linked server enumeration |
| `mongosh` | MongoDB | Authentication state, user and role listing (`getUsers`, role privilege inspection), server parameters |
| `redis-cli` | Redis | `AUTH`/`ACL` inspection, `INFO`, `CONFIG GET` for binding, protected mode, and persistence settings |

### Representative evidence queries (concepts)
Run the engine's documented catalog views rather than guessing: account lists, grant and role membership views, configuration/settings views, audit and log destination settings, and feature switches. Record the exact query or command with its output. Where a setting lives in a file (`pg_hba.conf`, `my.cnf`, Redis configuration), record the file path, the relevant lines, and the file's permissions — a world-writable configuration file is a finding regardless of its current contents.

### Tooling safety rules
- Prefer read-only commands. Any command that changes state — creating a test record, a test account, a test ACL — needs the scope record to allow it and the change to be logged and reverted.
- Password testing uses only the agreed account list and attempt ceiling, with delays that respect lockout policies. Stop at the first success per account and record it; do not continue guessing.
- Never point bulk extraction, benchmarking, or load tools at a production database as part of a security configuration review. They answer performance questions, not security ones, and they create the outage the assessment exists to prevent.
- Treat all client output as sensitive: transcripts contain account names, network layout, and sometimes connection strings. Store them under the data-handling rules recorded in scope.

## Evidence & reporting
Report every result as **Evidence -> Finding -> Path**. Version numbers and scanner output alone are not findings.

### Evidence to capture per instance
- Host, port, engine, and version, with the discovery output or banner that establishes them.
- Reachability matrix: which vantage points could connect, with the test used and its result.
- TLS posture: offered, required, certificate details, and the result of a clear-text connection attempt.
- Complete account list with hosts, methods, and privilege or role assignments, as exported from the engine's own catalogs.
- Configuration values for every checklist item assessed, quoted as read back from the running server — not only as written in files, since the two can differ.
- The failed-login test event and where it did or did not appear in logs and monitoring.
- Screenshots or transcripts for any unauthenticated access, showing only version data or the planted test value — never real records.

### Finding structure
Each finding states:

1. **Evidence** — the observed value, listing, or connection result, with the command or query that produced it and the vantage point it was produced from.
2. **Finding** — the security meaning in plain terms: what control is absent or misconfigured, and which data or capability it exposes.
3. **Path** — how an attacker chains it: for example, "Reachable from the user segment (Evidence A), the instance accepts the vendor default administrative login (Evidence B); that account holds file-write privileges (Evidence C), giving an attacker on any workstation a path to read application configuration files from the host and recover the application's own credentials."

### Severity guidance
- **Critical** — unauthenticated access, or default/weak administrative credentials, on an instance reachable from an untrusted network; or a demonstrated chain from database access to host command execution.
- **High** — administrative or file-level privileges held by application accounts on reachable instances; linked-server or backup paths that hand a low-value compromise a high-value one; authentication enabled but audit absent on a sensitive production instance.
- **Medium** — TLS not required, verbose version disclosure combined with unpatched versions, excessive accounts and stale access, logs kept only on the host under the administrator's control.
- **Low** — hardening deviations on instances reachable only from tightly controlled segments, with authentication, least privilege, and audit otherwise in place.

Rate the chain, not the checkbox: the same weak password is a different severity on an internet-facing instance, a user-segment instance, and a localhost-only instance. State the reachability in every rating.

### Report contents
- Estate summary: instances found versus instances expected, per engine, with the exposure matrix.
- Per-engine findings in Evidence -> Finding -> Path form, each with the exact remediation: the setting to change, the privilege to revoke, the account to remove.
- A privilege map: accounts against capabilities, so owners can see concentration of power at a glance.
- Audit readiness statement: for each production instance, what a future investigation could and could not prove from its logs.
- Quick wins separated from structural work: disabling an exposed listener is an afternoon; redesigning application accounts is a project. Do not blend them.
- Retest results with the new observed values beside the old, and a list of items accepted as risk by a named owner, where that is the outcome.

## Defence notes
Include the relevant notes with each finding so the report fixes as well as finds.

- **Bind narrowly, then firewall again.** Databases should listen only on the interfaces their applications use, and network controls should independently restrict sources to named application hosts. Either layer failing should still leave the database unexposed.
- **Never expose a database directly to the internet.** Administration and application access belong behind VPN, bastion, or private connectivity. If a cloud database has a public endpoint, that decision needs a named owner and a compensating control, not a default.
- **Require TLS with verification.** Offer it, require it, and make clients verify certificates. "TLS available" with clients configured to not verify is decoration.
- **Delete defaults on day one.** Remove anonymous and test accounts, set or disable vendor administrative accounts deliberately, and scan for them continuously — they reappear through restores and rebuilds.
- **One account per application, least privilege each.** Applications get the tables and operations they need and nothing else: no DDL in production runtime accounts, no file privileges, no grant options, no server administration.
- **Separate administration from use.** Named individual administrator accounts, multifactor access to the hosts and consoles around the database, and no shared `root`/`sa`/`postgres` usage in daily work.
- **Turn dangerous features off, not down.** Command execution, ad hoc external queries, untrusted-language extensions, and module loading should be disabled unless a named workload requires them — and then granted to the smallest identity that can carry the risk.
- **Backups are databases too.** Encrypt them, restrict them more tightly than the live system, test restores, and audit who reads them. Attackers prefer the copy with no audit logging.
- **Log off the box.** Connection, authentication, privilege-change, and administrative-action logs should stream to a system the database administrator cannot alter, with alerting on account creation, grants, and audit shutdown.
- **Patch and inventory continuously.** Most database breaches use known vulnerabilities or forgotten instances. An accurate, living inventory plus routine patching removes the easiest half of this entire checklist.
- **For Redis and MongoDB specifically:** treat them as databases, not plumbing. Authentication on, ACLs scoped per application, protected binding, TLS required, and dangerous commands renamed or disabled for application identities.

## Common mistakes
- **Scanning ports and calling it a database assessment.** An open port is the start of the questions, not the answer to any of them.
- **Reporting versions without reachability.** An old version on a localhost-only development instance and the same version internet-facing are different risks by orders of magnitude; reports that merge them mislead everyone.
- **Extracting real data to "prove" access.** A planted record, a catalog listing, or a version read proves the path. Pulling real records creates the very breach the assessment exists to prevent.
- **Password spraying production accounts without a ceiling.** Locking out the application's service account is an outage caused by the tester. Agree accounts, attempts, and timing in writing first.
- **Checking configuration files instead of the running server.** Files are edited and not reloaded; servers are reconfigured dynamically and drift from files. Read settings back from the live instance and record both when they differ.
- **Missing the second copy.** Replicas, restored clones, developer exports, backups, and analytics extracts routinely carry the same data with a fraction of the controls. The assessment covers copies or says explicitly that it does not.
- **Treating Redis and MongoDB as harmless caches.** Session stores hold live credentials; document stores hold the business. Their findings deserve the same severity logic as any relational system.
- **Ignoring the service account.** The operating system identity the engine runs as decides whether database compromise stays in the database. It is part of the assessment, not an infrastructure detail.
- **Listing privileges without judging them.** A grant list is evidence, not analysis. Every administrative and dangerous grant needs a named business reason or a removal recommendation.
- **Forgetting to check that logging works.** A configured audit destination that silently stopped writing is worse than none, because everyone believes they are covered. Always fire the test event.
- **Leaving test artifacts behind.** Test accounts, test databases, planted records, and opened firewall rules created for the assessment must be removed and the removal verified; otherwise the assessment itself becomes a finding in the next one.

## Self-check
Before closing an assessment that used this skill, confirm every item:

- [ ] Authorization and scope — targets, vantage points, accounts, credential-testing limits, and forbidden actions — were recorded before any probing or login attempt.
- [ ] Every discovered instance was reconciled against the inventory, and unregistered instances were reported as findings.
- [ ] Exposure results are labelled by vantage point; no reachability claim is made without the segment it was tested from.
- [ ] Authentication state was verified per instance, including whether authentication exists at all for MongoDB and Redis targets.
- [ ] Every account's effective privileges were reviewed, and every administrative or dangerous grant has a named reason or a removal recommendation.
- [ ] Configuration findings quote values read back from the running server, with file-based values recorded separately where they differ.
- [ ] TLS posture was tested, not assumed: clear-text attempt, required-TLS settings, and certificate validity are all recorded.
- [ ] Audit and logging were validated with a live test event per production instance, and the result is stated honestly where logging failed.
- [ ] No real business data was extracted; all demonstrations used catalog evidence or planted test records.
- [ ] Every finding is written as Evidence -> Finding -> Path, with severity reflecting the full chain including reachability.
- [ ] Test accounts, records, and access changes created during the assessment were removed and the removal verified.
- [ ] Assessment output (account lists, transcripts, privilege maps) is stored and destroyed per the data-handling record in scope.
- [ ] Every named technique in this file is real and sourceable; nothing is invented for length.

## Sources & references
- Vendor documentation: MySQL and MariaDB reference manuals
  (accounts, privileges, FILE and secure_file_priv, TLS options,
  audit plugins); PostgreSQL documentation (pg_hba.conf,
  roles and attributes, COPY TO and FROM PROGRAM, predefined
  pg_read_server_files, pg_write_server_files and
  pg_execute_server_program roles, logging); Microsoft SQL
  Server documentation (sp_configure, xp_cmdshell, CLR
  integration, linked servers, SQL Server Audit action groups);
  MongoDB manual (access control, SCRAM, built-in roles,
  auditing in Enterprise and Atlas, TLS modes); Redis
  documentation (protected mode, ACLs from Redis 6, TLS,
  CONFIG and MODULE command surface).
- pgAudit project documentation: log classes and the documented
  limitation that superusers cannot be reliably audited.
- Elastic documentation: security defaults change between
  Elasticsearch 7.x (security off unless enabled) and 8.x
  (security on by default), audit logging and TLS settings.
- Apache Cassandra documentation: AllowAllAuthenticator and
  AllowAllAuthorizer defaults, PasswordAuthenticator,
  CassandraAuthorizer, default cassandra superuser, native
  audit logging in 4.0 and later, and the cluster port set.
- OWASP Cheat Sheet Series, Database Security and NoSQL
  Security cheat sheets: hardening principles per engine.
- Center for Internet Security (CIS) Benchmarks (families for
  MySQL, MariaDB, PostgreSQL, SQL Server, MongoDB, Redis and
  cloud foundations) and DISA STIGs as baseline concepts;
  licensed benchmark text is not reproduced.
- Cloud provider documentation: Amazon RDS and Aurora,
  Google Cloud SQL and Azure SQL shared-responsibility and
  configuration material (parameter groups, flags, firewall
  and private endpoint models, snapshot sharing, log exports).
- MITRE ATT&CK knowledge base for technique framing of
  documented database abuse chains, and public vendor
  reporting on mass exploitation of unauthenticated MongoDB,
  Elasticsearch and Redis instances and on credential attacks
  against exposed MySQL and MSSQL services.
Contradictions resolved during research:
- Elasticsearch defaults: pre-8.x no-authentication defaults
  versus 8.x security-on defaults. This file states the version
  split explicitly instead of a single default claim.
- PostgreSQL password storage: md5-era guidance versus
  scram-sha-256 as the current default verifier (PostgreSQL 14
  and later). md5 is treated as legacy.
- Redis authorization: single-password-era guidance versus
  ACL users and TLS from Redis 6. Both are covered, versioned.
- MongoDB audit and encryption: Enterprise and Atlas features
  are not Community features; edition is recorded per finding.
- CREATEROLE power: PostgreSQL 15 tightened its semantics;
  chains are stated with the version qualification.



Verified entry points for the primary sources named above
(added so every load-bearing claim can be traced to its publisher):

- OWASP Cheat Sheet Series — Database Security Cheat Sheet. Relational-database hardening principles per engine. https://cheatsheetseries.owasp.org/cheatsheets/Database_Security_Cheat_Sheet.html
- OWASP Cheat Sheet Series — NoSQL Security Cheat Sheet. MongoDB/Redis/Cassandra failure modes and controls. https://cheatsheetseries.owasp.org/cheatsheets/NoSQL_Security_Cheat_Sheet.html
- PostgreSQL — Client Authentication (current documentation). pg_hba.conf records and authentication methods. https://www.postgresql.org/docs/current/client-authentication.html
- PostgreSQL — Database Roles (current documentation). Role attributes and predefined pg_* server-file roles. https://www.postgresql.org/docs/current/user-manag.html
- MySQL — MySQL 8.4 Reference Manual: Access Control and Account Management. Privileges, FILE, and secure_file_priv behaviour. https://dev.mysql.com/doc/refman/8.4/en/access-control.html
- MongoDB — Enable Access Control on Self-Managed Deployments (MongoDB Manual). SCRAM, built-in roles, and authorization model. https://www.mongodb.com/docs/manual/tutorial/enable-authentication/
- Redis — ACL (Redis Access Control List). ACL users, command/key restrictions from Redis 6. https://redis.io/docs/latest/operate/oss_and_stack/management/security/acl/
- Redis — Redis security. Protected mode, bind, and TLS guidance. https://redis.io/docs/latest/operate/oss_and_stack/management/security/
- Elastic — Minimal security setup (Elasticsearch). Security-on-by-default change in 8.x and TLS setup. https://www.elastic.co/guide/en/elasticsearch/reference/current/security-minimal-setup.html
- Apache Cassandra — Security (Apache Cassandra Documentation). PasswordAuthenticator/CassandraAuthorizer vs AllowAll defaults. https://cassandra.apache.org/doc/4.0/cassandra/operating/security.html

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
