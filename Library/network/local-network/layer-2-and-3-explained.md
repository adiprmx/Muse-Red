# Layer 2 and Layer 3, Explained: How a Local Network Really Moves

*You are here: Library ▸ Network Attacks ▸ Local Network — up to the [Local Network index](README.md) · [Network branch](../README.md) · [Library front door](../../README.md)*
**Level:** <kbd>Going deeper</kbd> — builds directly on trunk chapter 02; every new term is still explained at first use.

```mermaid
flowchart LR
    A["Library"] --> B["Network Attacks"]
    B --> C["Local Network"]
    C --> D["Layer 2 and Layer 3, Explained"]
```

Trunk chapter 02 introduced the local network from zero: a LAN is
a neighbourhood, a switch sorts its internal post, a router is the
way out, and DHCP hands a newcomer its address and directions.
This chapter is the deeper rung under that picture. It takes the
same neighbourhood apart slowly enough to see the machinery move:
the two address systems every machine carries at once, the table
a switch quietly builds, the shouted question that ties the two
systems together, and the two helpful strangers a newcomer
believes on arrival.
Then it turns, the way this Library always turns: each of those
mechanisms works because it *trusts* something, and the classic
abuses are nothing more than those trusts, answered dishonestly.

> [!NOTE]
> **At a glance:** A local network moves traffic using two address
> systems at once — the <mark>MAC address</mark>, burned into the
> hardware, and the <mark>IP address</mark>, rented from the
> network — and a small set of polite protocols that translate,
> assign, and look up those addresses without checking who
> answered.
> - The walk: read your own machine's addresses and routes, watch
>   a switch's logic and an ARP exchange, then cross a router.
> - The turn: every mechanism's trust assumption, named — and the
>   classic abuse each assumption invites.
> - The defence: the switch and router controls that check the
>   claims the protocols themselves never check.

**Before you start:** you need the trunk foundations first —
[02 · Networks, systems, and identity](../../02-foundations-networks-systems-and-identity.md),
which introduces LANs, switches, routers, and DHCP from zero, and
[05 · Reading logs and packets](../../05-foundations-reading-logs-and-packets.md),
which teaches how to read a packet capture line by line. This
chapter assumes that vocabulary and goes one level underneath
it. You also need a network that is yours — your home LAN, or a
lab you built — because the second half of this chapter is about
what a dishonest participant can do.

> [!CAUTION]
> **The gate:** Listening to your own machine's view of your own
> network is learning. Sniffing a neighbour's traffic, or
> spoofing an address, on a network that is not yours is
> interception. Every technique named in this chapter is written
> for a lab or a network you own, or for an engagement whose
> written scope names the segment, the VLANs, and the protocols
> approved for testing.

**The full reference:** this chapter is the guided walk; the
complete, dense reference it is drawn from — every Layer 2 and
Layer 3 attack family in depth, and the countermeasure checks —
is the skill file: [Arsenal/network/offensive-network-attacks/SKILL.md](../../../Arsenal/network/offensive-network-attacks/SKILL.md).
When this chapter walks one path, the skill holds the whole map.

## First, the permission gate — in plain words

> **The big idea:** On a shared wire, the distance between
> observing and interfering is one transmitted frame — so the
> permission is written down before any frame is sent.

The skill this chapter accompanies is blunt about its gate, and
the bluntness is earned: every technique in the network branch is
*active*. Reading about ARP changes nothing on any network;
sending one crafted ARP reply changes a cache on a real machine.
So before any active step, the operator records the work in
writing:

| Field | What to record |
|---|---|
| Target | Segments, VLAN IDs, subnets, switch and router identifiers in scope |
| Scope | Included sites, labs, ports, and protocols approved for manipulation |
| Exclusions | Segments, VLANs, devices, and protocols explicitly out of scope |
| Permission | Engagement name, authorizer, date window, and rules of engagement reference |
| Position | Physical port, access VLAN, and test host identity used for testing |
| Safety limits | Maximum frame and packet rates, prohibited flooding levels, quiet hours |
| Stop conditions | Loss of connectivity, topology storms, user impact, or device alarms that require pausing |
| Rollback | How poisoned state is flushed: cache expiry, port bounce, table clear by owner |
| Contacts | Network owner and escalation contact for suspected impact |

The rules that follow from that record, in everyday language:
lab first, because one bad announcement can disturb a whole
segment; one variable at a time, so the observed effect has one
cause; the lowest rate that proves the point — a handful of
frames proves a cache can be poisoned, while thousands prove
only that flooding disrupts, which is destruction, not testing;
and restore what you changed, verifying the network is back at
its baseline. Your own network needs no paperwork, but it
deserves the same discipline: this chapter's captures are
passive readings of your own machine's traffic, and that line
is never crossed here.

One distinction to fix before we begin, because the chapter
hangs on it. The skill names three ideas the tester must hold
throughout. A <mark>trust assumption</mark> is the belief a
protocol places in an announcement it cannot verify.
<mark>Forwarding state</mark> is the mutable tables — caches,
lease lists, routing tables — that decide where traffic goes.
And <mark>position</mark> is where a participant sits: which
segment, which VLAN, which switch port — because position
decides which forwarding state a participant can influence.
Every abuse later is one trust assumption, met from one
position, changing one piece of forwarding state.

## Two address systems: the name burned in and the rented address

> **The big idea:** A machine answers to two names at once — one
> it was born with and cannot change, and one the neighbourhood
> lends it for as long as it stays.

Stand in the neighbourhood from chapter 02 and watch a single
delivery: your laptop sends a file to the printer down the hall.
Before it can happen, two questions must be answered. *Which
street and which house?* — the question of routing. And then,
inside the street: *which front door, exactly?* Local networks
keep those questions separate, give each its own address system,
and run both at once. That split is the idea this chapter is
built on.

The first system works at what the layered model calls
<mark>layer 2</mark>, the link layer: delivery inside one local
network, one hop across one physical neighbourhood. Its address
is the <mark>MAC address</mark> (Media Access Control address):
48 bits, written as six pairs of hexadecimal digits separated by
colons, assigned to the network hardware itself. The first half
identifies the chip's manufacturer — the <mark>OUI</mark> — and
the second half is that manufacturer's serial number for the
chip. It is, in the phrase this chapter will keep using, the name
burned into the hardware: a laptop's Wi-Fi card carries the same
MAC address in every café and office it ever visits. (The modern
footnote: phones and laptops now often *randomize* the MAC they
present to each Wi-Fi network, because a permanent name turned
out to be a tracking device. The burned-in name still exists
underneath; what changed is how often the machine uses it.)

The second system works at <mark>layer 3</mark>, the network
layer: delivery *between* neighbourhoods. Its address is the
<mark>IP address</mark> — in the form this chapter mostly meets,
an IPv4 address (RFC 791): 32 bits, written as four decimal
numbers separated by dots, like `192.168.10.50`. IPv6 (RFC 8200)
is the same idea at a larger scale: 128 bits, written in
hexadecimal groups. An IP address is not a property of the
machine; it is a property of the machine's *current tenancy*:
the network lends it — usually through DHCP, below — and takes
it back when the machine leaves or the lease expires. The same
laptop is `192.168.10.50` at home, and something else entirely
at the office.

Why keep both? Because each system is good at exactly the job the
other is bad at. The layer 3 address is *structured*: it encodes
which neighbourhood the machine is in, so routers — which cannot
know every machine on Earth — can work from street names alone.
The layer 2 address is *final*: it names the exact piece of
hardware on this street, so the last hop lands on a physical
door. The pair, held side by side:

| | MAC address (layer 2) | IP address (layer 3) |
|---|---|---|
| What it names | One network interface — one piece of hardware | One tenancy — a machine's place in one network, right now |
| Who assigns it | The hardware manufacturer, at the factory | The network the machine joins (usually via DHCP) |
| Scope | One local network — it is never routed beyond it | The whole internet — it is what routers route by |
| Changes when | The hardware changes (or the OS randomizes it per network) | The machine moves networks, or its lease is renewed differently |
| Written as | `8c:85:90:1a:2b:3c` — six hex pairs | `192.168.10.50` — four decimal numbers (IPv4) |
| Analogy | The name burned over the front door | The rented flat's address, valid while you live there |

```diff
- An IP address identifies the machine itself, wherever it goes
+ An IP address is rented from the network the machine is on; the MAC address is the one the hardware carries everywhere
```

Two vocabulary words ride on this split. A unit of layer 2
traffic — an Ethernet header carrying MAC addresses, plus its
payload — is a <mark>frame</mark>. A unit of layer 3 traffic —
an IP header carrying IP addresses, plus its payload — is a
<mark>packet</mark>. On a real wire the two nest: every packet
crosses a local network *inside* a frame, the way a letter with
a full postal address travels in the postman's hand to one
specific door. And here is the consequence that quietly
generates this entire branch: when a packet crosses to the next
neighbourhood, the packet survives intact — same source IP, same
destination IP — but it is re-wrapped in a *new frame at every
hop*, addressed to the next router's MAC. Whoever can influence
which MAC a machine writes on its frames influences where its
traffic physically goes — without touching the letter at all.

## Reading your own machine: the view from one desk

> **The big idea:** Everything this chapter explains is already
> visible from your own machine, with four commands that change
> nothing.

Theory is cheap; your own laptop already holds every table this
chapter is about. Meet the cast of the worked example — a small,
ordinary lab network:

| Host | IP address | MAC address | Role |
|---|---|---|---|
| Your laptop | `192.168.10.50` | `8c:85:90:1a:2b:3c` | The desk you are sitting at |
| The gateway | `192.168.10.1` | `00:1d:7e:0a:10:01` | Router, DHCP server, and DNS forwarder in one box |
| The lab server | `192.168.10.20` | `00:0c:29:7d:3e:55` | A virtual machine on a bigger host |
| The printer | `192.168.10.60` | `b8:27:eb:5d:90:12` | Down the hall, asleep most of the time |

All four sit in one subnet, `192.168.10.0/24`, attached to one
switch inside the gateway box. Now interrogate your own machine
with the modern Linux tool, `ip`:

```bash
ip addr show eth0
```

```text
2: eth0: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 qdisc fq_codel state UP group default qlen 1000
    link/ether 8c:85:90:1a:2b:3c brd ff:ff:ff:ff:ff:ff
    inet 192.168.10.50/24 brd 192.168.10.255 scope global dynamic noprefixroute eth0
       valid_lft 86392sec preferred_lft 86392sec
```

Read it as the two address systems on adjacent lines. The
`link/ether` line is layer 2: your burned-in name,
`8c:85:90:1a:2b:3c`, beside `brd ff:ff:ff:ff:ff:ff` — the
<mark>broadcast</mark> address, the one MAC that means *every
machine on this local network at once*. The `inet` line is
layer 3: your rented address, `192.168.10.50`, the word
`dynamic` confessing that DHCP lent it, and a day's lifetime
counting down.

The second command shows the machine's <mark>routing
table</mark> — the directions it consults for every packet:

```bash
ip route
```

```text
default via 192.168.10.1 dev eth0 proto dhcp metric 100
192.168.10.0/24 dev eth0 proto kernel scope link src 192.168.10.50 metric 100
```

Two lines, and they are the entire local-versus-foreign decision
from chapter 02, written out. The second line says the range
`192.168.10.0/24` is *local* — reachable directly on `eth0`. The
first says everything else — `default` — goes via
`192.168.10.1`, the <mark>default gateway</mark>. Notice what is
*not* in the table: any MAC address. The routing table thinks
purely in layer 3; the translation to a front door happens one
step later, in a different table — the ARP section's subject.

> [!TIP]
> Run these two commands on your own machine before reading on,
> and keep the output beside the chapter. Every output excerpt
> that follows will make more sense against your own — and the
> habit being built is the operator's first phase in the skill:
> record the baseline. You cannot recognize an abnormal table
> until you know precisely what your normal one looks like.

## The switch: the building's mailroom

> **The big idea:** A switch delivers each frame to one door
> because it keeps a notebook — and the notebook is written by
> watching, not by checking.

Chapter 02 called the switch the LAN's internal post sorter.
Here is the sorting, at working depth. Picture a mailroom clerk
who has never been given a tenant list. The first morning, a
letter arrives for a name the clerk does not know, so it is
carried to *every* door on the floor — inefficient, and effective.
But the clerk also watches the outgoing post: every letter a
tenant hands in has a return address, and the clerk notes *that
name came from that door.* Within a day the book covers everyone
who sends anything, and almost every letter goes straight to one
door. The book is never verified — it is a memory of what was
observed.

A real switch is that clerk. Its notebook is the <mark>CAM
table</mark> (Content Addressable Memory — the switch industry's
name for the MAC-address table): a list of *MAC address → switch
port* pairs. The switch learns an entry the moment a frame
*arrives* on a port: the frame's source MAC is written down
against that port, no questions asked, because in the design
there are no questions that could be asked. Delivery follows
the book:

- If the destination MAC is in the table, the frame leaves by
  that one port only — the normal case, and the reason a switched
  network is not a shouting room.
- If the destination MAC is *not* in the table, the switch
  <mark>floods</mark> the frame: a copy goes out of every other
  port, like the clerk's first morning. Somebody answers, the
  answer teaches the table, and the flooding stops.
- If the destination is the broadcast address
  `ff:ff:ff:ff:ff:ff`, the frame is flooded by definition:
  everyone, every time.

Entries do not live forever. The switch ages them out — five
minutes is a common default — because tenants move: a laptop
unplugged from one port must not have its post delivered to the
empty desk. The table is a rumour with an expiry time. Hold
that shape in mind — *learned by watching, never verified,
quietly expiring* — because you are about to meet it again, one
layer up, wearing a different name.

> [!NOTE]
> A device that floods *every* frame to every port, always, is a
> **hub** — the switch's ancestor, now essentially extinct. On a
> hub, every participant hears everything by design; on a switch,
> a participant hears only its own traffic, broadcasts, and
> floods — *unless someone arranges otherwise*. Arranging
> otherwise is what this chapter's security turn is about.

```diff
- A switch sends every frame to everyone on the network
+ A switch learns MAC-to-port pairs by watching source addresses, and delivers each frame to the one port it has learned — flooding only what it does not know yet
```

## ARP: shouting "who has this address?"

> **The big idea:** The bridge between the two address systems is
> a shouted question with no bouncer — any answer is believed,
> and the last answer wins.

Now the gap. Your laptop wants to send a packet to the lab
server, `192.168.10.20`. The routing table has already said
*local — deliver directly*. But direct delivery happens at layer
2, in a frame, and a frame needs a destination MAC — and the
laptop does not know the server's MAC. It knows a rented address;
it needs a burned-in name. The protocol that translates between
the two systems is <mark>ARP</mark>, the Address Resolution
Protocol, specified in RFC 826 in 1982 — older than the web, and
designed, like everything from its era, for a room full of
colleagues.

ARP's method is disarmingly simple. The laptop builds a small
question — *who has 192.168.10.20? Tell 192.168.10.50* — wraps it
in a frame addressed to the broadcast MAC, and shouts it to the
whole local network. Every machine hears the question; only the
machine that holds `192.168.10.20` is expected to answer, with a
frame that says, in effect: *192.168.10.20 is at
00:0c:29:7d:3e:55.* The laptop writes that pairing into its own
notebook — the <mark>ARP cache</mark>, also called the neighbour
table — and can now build frames for the server directly.

You can read your own machine's notebook with either spelling —
`arp -a`, or the modern `ip neigh`:

```bash
arp -a
ip neigh
```

```text
_gateway (192.168.10.1) at 00:1d:7e:0a:10:01 [ether] on eth0
lab-server (192.168.10.20) at 00:0c:29:7d:3e:55 [ether] on eth0
printer (192.168.10.60) at b8:27:eb:5d:90:12 [ether] on eth0
```

```text
192.168.10.1 dev eth0 lladdr 00:1d:7e:0a:10:01 REACHABLE
192.168.10.20 dev eth0 lladdr 00:0c:29:7d:3e:55 STALE
192.168.10.60 dev eth0 lladdr b8:27:eb:5d:90:12 REACHABLE
```

The two outputs are the same notebook in two dialects —
`lladdr` is simply "link-layer address", the MAC. The state
words are the cache's ageing made visible: `REACHABLE` means
recently confirmed; `STALE` means past its freshness window,
to be revalidated next time it is needed.

And you can watch the shout itself. `tcpdump`, the standard
capture tool, prints only the translation traffic with the
filter `arp`:

```bash
sudo tcpdump -i any -nn arp
```

```text
14:02:11.104213 ARP, Request who-has 192.168.10.1 tell 192.168.10.50, length 46
14:02:11.104688 ARP, Reply 192.168.10.1 is-at 00:1d:7e:0a:10:01, length 46
14:02:11.105001 IP 192.168.10.50.51514 > 192.168.10.1.53: 4242+ A? printer.lab.example. (37)
```

This is a lab capture, from the network in the table above, and
it rewards a slow reading. The flags matter first: `-nn` tells
tcpdump *not* to translate numbers into names, so what you see
is the traffic itself, not a second round of the very protocols
you are studying. Line one is the shout: your laptop asking the
whole room who holds the gateway's address. Line two, less than
half a millisecond later, is the gateway answering with its MAC.
Line three is the payoff: an ordinary IP packet — a DNS query,
the next section's subject — finally able to leave, because the
frame it rode in could at last be addressed. Notice the order of
the lines. Layer 3 waited for layer 2. It always does.

```mermaid
flowchart TD
    A["Packet ready for 192.168.10.20"]
    B{"Is the MAC in the ARP cache?"}
    C["Build the frame and send it"]
    D["Broadcast an ARP request: who has this IP?"]
    E["The holder replies with its MAC"]
    F["Write IP to MAC into the ARP cache"]
    A --> B
    B -->|"yes"| C
    B -->|"no"| D
    D --> E
    E --> F
    F --> C
```

Now the sentences this chapter has been walking toward. RFC
826's design contains no authentication:

- ARP has no proof of identity. A reply is a *claim* — "that IP
  is at this MAC" — and the protocol carries nothing that could
  distinguish the holder's claim from anyone else's.
- Most systems accept replies they never asked for. An
  unsolicited reply — a <mark>gratuitous ARP</mark>, in the
  protocol's own vocabulary — updates an existing cache entry,
  because it was designed as a courtesy announcement ("my address
  has changed, update your books") for a cooperative room.
- Last answer wins. If two replies claim the same IP, the cache
  holds whichever arrived most recently.

> [!IMPORTANT]
> Read those three properties again, slowly: together they are
> the most consequential paragraph in this chapter. Any machine
> on the local network can announce, at any time, *the gateway's
> IP is at my MAC* — and every machine that hears it will update
> its notebook and start addressing its gateway-bound frames to
> the announcer. No password is guessed, no software exploited,
> no bug triggered. The protocol simply believes, exactly as
> designed. The security turn gives this its proper name.

## Routers and the hop to layer 3

> **The big idea:** A switch moves frames inside one
> neighbourhood; a router moves packets between neighbourhoods —
> and crossing over means the frame is discarded and rebuilt
> while the packet travels on.

So far, everything has happened inside one street. But your
laptop's traffic mostly wants to *leave*: to another subnet in
the building, or out to the internet entirely. That is the
router's job. Suppose a second subnet exists in the building,
`192.168.20.0/24`, and your laptop sends a packet to
`192.168.20.50` — a machine there. (Same last number, different
street: the addresses rhyme and mean nothing alike.)

The routing table's verdict is *foreign*. So the laptop builds a
frame addressed **not** to the destination, but to the gateway.
The packet inside carries `192.168.20.50` as its destination IP —
end to end, unchanged — while the frame around it carries the
gateway's MAC, `00:1d:7e:0a:10:01`, because the gateway is the
only machine on *this* street the frame can usefully be handed
to. The gateway receives the frame, strips and discards it — its
job is done — reads the packet, consults its own routing table,
and finds the destination subnet on another of its interfaces.
It then does on the far street exactly what your laptop did on
this one: ARPs for `192.168.20.50` if it must, builds a
*brand-new frame* addressed to that machine's MAC, and sends it.
That whole hand-off — one router receiving a packet and passing
it onward — is a <mark>hop</mark>.

Two consequences follow. First, a router has a MAC and an IP
*per interface* — one identity per street it stands on; the box
in the cupboard is a switch and a router sharing a power supply,
but the *jobs* are distinct. Second, because frames are rebuilt
at every hop, the MAC addresses in a capture tell you only about
the *last* street the packet crossed — never its origin. Layer
2 evidence is local evidence.

The two jobs, side by side:

| | Switch (layer 2) | Router (layer 3) |
|---|---|---|
| Moves | Frames | Packets |
| Decides by | Destination MAC address | Destination IP address |
| Its notebook | CAM table: MAC → port | Routing table: network → next hop |
| Scope of one decision | Inside one subnet | Between subnets, toward the world |
| Learns its table by | Watching source MACs arrive | Configuration, and routing protocols between routers |
| Rewrites on the way through | Nothing — the frame is forwarded as received | The whole frame — a new one is built for the next street |

```mermaid
flowchart TD
    A["Laptop 192.168.10.50"]
    B["Switch: frame to the gateway MAC"]
    C["Gateway: packet read, frame discarded"]
    D["Routing table: 192.168.20.0/24 is on the far interface"]
    E["New frame built for the far street"]
    F["Host 192.168.20.50"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

## Subnets and the netmask: how much of the address is the street name

> **The big idea:** A subnet is a street, the netmask is the rule
> that says where the street name ends and the house number
> begins — and every machine applies that rule to every packet it
> sends.

Chapter 02 said every address travels paired with a rule for
telling local from foreign. That rule deserves its own slow
pass, because the routing table's verdict is computed from it
fresh for every destination.

An IPv4 address is 32 bits. A <mark>subnet</mark> is what you get
when the network declares: *the first so many of those bits name
the street; the remaining bits name the house.* The declaration
is written two ways. As a <mark>netmask</mark>, it is a second
dotted address whose ones mark the street part:
`255.255.255.0` says the first three numbers are the street, the
last is the house. In the compact spelling, a slash and a count
— `/24` — says the same thing: twenty-four street bits. So
`192.168.10.0/24` names a street — *192.168.10* — with houses
numbered `.1` to `.254`, and `192.168.10.50/24` says: this
machine is house 50 on that street.

| Piece | In `192.168.10.50/24` | Meaning |
|---|---|---|
| Network address | `192.168.10.0` | The street itself; never assigned to a machine |
| This host | `192.168.10.50` | House 50 on the street |
| Broadcast address | `192.168.10.255` | Every house on the street at once (the IP-level broadcast) |
| Default gateway | `192.168.10.1` | By convention, often house 1 — the way off the street |
| Usable houses | `.1` – `.254` | 254 addresses a /24 can hold |

The local-or-foreign test is then pure arithmetic: mask the
destination, mask my own address, compare the street parts.
Equal — the destination is a neighbour; ARP for its MAC and
deliver directly. Different — a foreigner; ARP for the
*gateway's* MAC and hand the packet over. In both branches the
machine ARPs for *somebody*; the mask only decides *whose* front
door the frame goes to.

> [!WARNING]
> A wrong netmask is one of the quietest faults in networking.
> Set a mask too wide — `/16` where the street is really a `/24`
> — and the machine will ARP, hopefully and forever, for
> addresses on other streets that can never answer, instead of
> asking the gateway. Set it too narrow and it hands even its
> neighbours' traffic to the gateway, which forwards it back
> onto the same street. Both machines are "on the network", and
> both are broken in a way only this model explains.

## The two helpful strangers: DHCP and DNS on the LAN

> **The big idea:** A newcomer to a network knows nothing — not
> its address, not the way out, not anyone's name — and believes
> the first stranger who answers each of its questions.

Return to the moment a machine joins the network. It has its
burned-in MAC and nothing else: no IP address, no gateway, no
way to ask for directions, because asking requires an address.
The solution is a shout into the dark.

<mark>DHCP</mark>, the Dynamic Host Configuration Protocol (RFC
2131), runs a four-message exchange remembered by its initials:
<mark>DORA</mark>. The newcomer **Discovers**: it broadcasts —
at layer 2 to `ff:ff:ff:ff:ff:ff`, at layer 3 to
`255.255.255.255`, from the placeholder address `0.0.0.0` — a
message that says *I am new, I have nothing, is anyone handing
out addresses?* A DHCP server **Offers**: an address from its
pool, with a lease time, plus the directions that make the
address usable — the subnet mask, the default gateway (option 3,
in the protocol's numbering), and the DNS servers (option 6). The
newcomer **Requests** the offered address, in another broadcast,
so other servers who offered know they were not chosen. The
server **Acknowledges**, and the lease begins. That exchange is
where every fact on your laptop's `inet` line came from — and
it has no authentication on either side: the newcomer cannot
prove the offer came from the real server, and the server
cannot prove the newcomer is who its MAC claims.

The second stranger answers the other unavoidable question.
Machines route by numbers, but people ask for names — and
chapter 01 introduced <mark>DNS</mark>, the Domain Name System,
as the directory that translates. On a LAN, the shape worth
noticing is *where the answers come from*: the address of the DNS
server your machine asks was itself handed over by DHCP, in
option 6, by the same unverifiable exchange. In our lab network
the gateway wears that coat too — `192.168.10.1` receives the
queries (you saw one in the tcpdump capture above, aimed at port
53) and forwards them onward. The chain of belief is worth
saying out loud: your machine believes the DNS answers because
it believes the server DHCP named, and it believes DHCP because
DHCP answered. Two strangers, each vouching for the next,
neither checked.

> [!NOTE]
> Neither stranger is a villain — a network where every address
> were configured by hand would serve a dozen machines and
> collapse at a hundred. DHCP and DNS are how networks scale.
> The point is narrower: their helpfulness is *unauthenticated
> by design*, so where that matters, the checking has to be
> bolted on around them — which is what the security turn's
> controls do.

## VLANs: invisible walls inside one switch

> **The big idea:** A VLAN is a street drawn in configuration
> rather than in cabling — one physical switch behaving as
> several separate switches that cannot hear each other.

One piece of furniture remains, and it turns a single room into
several. A growing network eventually wants separation: the
office PCs should not share a broadcast room with the guest
Wi-Fi, the cameras, or the finance department — because chapter
02's flat-room problem means any participant can shout at, ARP
for, and attempt every trick in this chapter against everyone
else in the room. The physical answer — separate switches per
group — is expensive and rigid. The configured answer is the
<mark>VLAN</mark>, the Virtual LAN, standardized as IEEE 802.1Q.

The mechanism is small. The switch is told which ports belong to
which numbered virtual network — VLAN 10 for staff, VLAN 20 for
guests, say. From then on it keeps *a separate CAM table and a
separate broadcast room per VLAN*: a frame entering on a VLAN
10 port can only leave by VLAN 10 ports, and a broadcast in
VLAN 20 is never heard in VLAN 10. The wall is invisible — same
box, same lights — but at layer 2 it is as real as separate
hardware. Where a frame must travel between two switches and
keep its identity, the sending switch inserts a small
<mark>802.1Q tag</mark> into the frame: four bytes carrying the
VLAN number. A link carrying several VLANs at once is a
<mark>trunk</mark>; a link carrying one VLAN, untagged, for an
end device, is an <mark>access port</mark>. And to *talk
between* VLANs at all, traffic must go up a layer and through a
router — which is why the router is where inter-VLAN policy
lives.

> [!WARNING]
> One trunk detail carries a disproportionate share of the
> security turn below. Every trunk has a **native VLAN**: the one
> VLAN whose frames cross that trunk *without* a tag, by an old
> compatibility convention. Tagging is the wall's brickwork; the
> native VLAN is a door everyone agreed to pretend was wall. The
> skill's hardening rules — never let the native VLAN be one that
> access ports use — exist because of one trick, named below.

## The security turn: every kindness is a trust assumption

> **The big idea:** Nothing in this chapter was a bug. Each abuse
> is a mechanism doing exactly what it was designed to do, for a
> participant who was never supposed to be in the room.

Assemble the chapter. A switch learns who is where by watching
source addresses it cannot verify. ARP fills every notebook from
answers it cannot verify. DHCP hands a newcomer its entire
configuration from a server it cannot verify, and DNS answers
come from whichever server that exchange named. VLANs wall the
rooms apart — by configuration, on ports that in some estates
still *negotiate* their role with whatever plugs in. Each
mechanism's <mark>trust assumption</mark>, and its classic abuse:

| Mechanism | What it trusts | The classic abuse | The control that checks it |
|---|---|---|---|
| CAM learning | A frame's source MAC is its sender's true address | MAC spoofing and, at flood scale, CAM exhaustion that turns the switch back into a hub | Port security: per-port MAC limits and violation actions |
| ARP | A reply — even an unasked one — truthfully pairs an IP with a MAC | <mark>ARP spoofing</mark> (cache poisoning): claim the gateway's IP at the attacker's MAC, and inherit its traffic | <mark>Dynamic ARP Inspection</mark>, which validates ARP against the DHCP snooping binding table |
| DHCP | The first plausible Offer is the real server; a Discover is a real newcomer | <mark>Rogue DHCP</mark>: win the offer race and hand victims an attacker gateway and DNS; or starve the pool with forged Discovers | DHCP snooping: only trusted ports may answer, offers on access ports are dropped |
| DNS on the LAN | The resolver DHCP named is honest, and its answers are true | Resolver replacement via rogue DHCP, then answer forgery from the forwarding position | Validating resolvers, DNS-over-TLS/HTTPS where deployed — and securing the DHCP that names the resolver |
| VLAN separation | Ports stay in the role configuration gave them; tags are stripped honestly | <mark>VLAN hopping</mark>: negotiate a trunk with the switch, or double-tag a frame through the native VLAN | Static access mode with negotiation disabled; a dedicated, unused native VLAN |

Take the first abuse slowly, because the rest of this branch
stands on it. **ARP spoofing** — cache poisoning — needs no
exploit and no malware. The attacker, an ordinary participant on
the segment, simply sends gratuitous ARP replies: to the victim,
*the gateway's IP is at my MAC*; to the gateway, *the victim's IP
is at my MAC*. Both notebooks update, exactly as RFC 826 designed
them to. From that moment, frames the victim means for the
internet arrive at the attacker's machine — which forwards them
onward, so nothing appears broken — and the attacker holds a
<mark>forwarding position</mark>: on the path, able to observe
everything the victim sends in clear text, and to modify or
redirect what it chooses. The skill's ARP deep dive records the
mechanics a tester must hold: enable forwarding first or the
proof becomes an accidental denial of service; a single poison
proves the flaw but fades with the cache timer, so persistence
is a low, steady re-announcement; and the evidence that counts
is the victim's own cache, before and during — not the tool's
banner.

The other two abuses stay, in this chapter, at concept level —
the skill carries their full mechanics. A **rogue DHCP server**
wins the newcomer's trust race: answer the Discover first, and
the victim's gateway and DNS are whatever you say they are — you
have not corrupted the directory, you *are* the directory. And
**VLAN hopping** attacks the invisible wall itself, two ways: by
*switch spoofing*, where a port left in a dynamic mode can be
talked into becoming a trunk by a participant pretending to be
another switch; or by *double tagging*, where a frame wearing
two 802.1Q tags — outer for the native VLAN, inner for the
target — is stripped of its outer tag by the first switch and
delivered, one-way, into a VLAN its sender was never assigned.

> [!IMPORTANT]
> The defences in the table's last column share one shape: since
> the protocols cannot check their claims, **the infrastructure
> checks the claims for them**. DHCP snooping builds the one
> true notebook — which IP was leased to which MAC on which
> port — and Dynamic ARP Inspection refuses any ARP reply that
> disagrees with it. Port security caps how many MACs a port may
> learn. None of these change the protocols; all of them change
> whether a lie survives contact with the switch. The skill's
> segment inventory is exactly this: which checks are present,
> and which trusts are still naked.

> [!NOTE]
> Where this leads: winning the forwarding position is only the
> beginning. What an attacker can do *from* that position —
> read, relay, and rewrite other people's conversations, and
> how TLS and certificate checking shrink that power — is the
> planned companion leaf, `mitm-explained`, on this same twig.
> The skill's boundary is the same: these techniques *gain*
> position; exploiting intercepted traffic is separate work,
> with its own authorization line.

```mermaid
flowchart TD
    A["One participant stops being polite"]
    B["ARP: claim the gateway IP at my MAC"]
    C["DHCP: answer the newcomer first"]
    D["VLAN: negotiate or double-tag across the wall"]
    E["Forwarding state now points at the attacker"]
    F["Traffic transits a machine it was never addressed to"]
    A --> B
    A --> C
    A --> D
    B --> E
    C --> E
    D --> E
    E --> F
```

```diff
- These attacks work because the protocols are broken and need replacing
+ These attacks work because the protocols trust exactly as designed — the fix is infrastructure that checks the claims the protocols cannot
```

## The story, retold in one breath

> **The big idea:** Read every local network the same way: two
> address systems, a handful of notebooks, and the question —
> who was believed, and on what evidence?

> A machine carries a name burned into its hardware and rents a
> second name from the network it joins. Switches deliver by the
> first name, routers by the second, and ARP — a shouted question
> from 1982 — translates between them into notebooks that every
> machine keeps and none verifies. DHCP rents the names out, DNS
> looks them up, VLANs divide the room into quieter rooms, and
> every kindness is a trust assumption awaiting a dishonest
> answer.

Learn to walk a local network the way you walked this one —
naming each notebook, each shout, each helpful stranger, and
asking of every entry *who told you that, and how do you know?*
— and you hold this branch's subject in one habit of mind.

## Sources & references

> **The big idea:** Every load-bearing claim in this chapter
> traces to a public specification or the skill — check them.

- RFC 826 — An Ethernet Address Resolution Protocol. The original
  ARP specification: the request/reply exchange and the cache
  update rules the security turn rests on. https://www.rfc-editor.org/rfc/rfc826
- RFC 791 — Internet Protocol. The IPv4 specification behind
  layer 3. https://www.rfc-editor.org/rfc/rfc791
- RFC 8200 — Internet Protocol, Version 6 (IPv6) Specification.
  The same layer 3 idea at 128 bits.
  https://www.rfc-editor.org/rfc/rfc8200
- RFC 2131 — Dynamic Host Configuration Protocol. The DORA
  exchange and the option assignments (router, DNS).
  https://www.rfc-editor.org/rfc/rfc2131
- IEEE 802.1Q — Bridges and Bridged Networks. The standard
  defining VLAN tagging, trunks, and the native VLAN.
  https://standards.ieee.org/standard/8021Q-2022.html
- tcpdump documentation — the capture tool and filter language
  used for the ARP capture in this chapter.
  https://www.tcpdump.org/manpages/tcpdump.1.html

The full reference for everything in this chapter — the ARP,
DHCP, and VLAN families in depth — is the skill file linked at
the top: [Arsenal/network/offensive-network-attacks/SKILL.md](../../../Arsenal/network/offensive-network-attacks/SKILL.md).

---
*Part of Muse-Red by adip (adiprmx) — the original library at github.com/adiprmx/Muse-Red. © 2026 adip, licensed under the Muse-Red License (MRL) v1.0.*
