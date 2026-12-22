# Diagram types beyond the common ones

Working examples of the types that Mermaid's own renderer draws here. Pick the
one whose shape matches the thing being explained; the common types (flowchart,
sequence, class, ER, state, gantt and so on) are often still the clearest.
Mermaid 13 has more syntax than shown: https://mermaid.js.org/syntax/ has a page
per type.

Letters outside plain ASCII, such as Turkish ones, are refused by Mermaid in
`sankey` names, `eventmodeling` names and `railroad` rule names, so write those
without them. In `wardley`, quote the name: `component "Müşteri" [0.95, 0.60]`.
The other types take any letters.

## Relationships and flow

### swimlane

Who owns each step; a flowchart whose subgraphs are lanes. Fits the terminal best as `TB`.

```mermaid
swimlane TB
  subgraph Customer
    ask[Ask for help]
  end
  subgraph Support
    triage[Triage] --> answer[Answer]
  end
  ask --> triage
```

### usecase

What each kind of user can do.

```mermaid
usecase
  actor User("User")
  actor Admin("Admin")
  Login("Log in")
  Manage("Manage users")
  User --> Login
  Admin --> Manage
```

### C4Context

The systems, people and links of an architecture. Also `C4Container`, `C4Component`, `C4Dynamic`, `C4Deployment`. Boxes are large, so keep to about six and their descriptions short.

```mermaid
C4Context
  Person(user, "User")
  System(app, "App", "Takes orders")
  System_Ext(mail, "Mail service")
  Rel(user, app, "Orders")
  Rel(app, mail, "Sends")
```

### requirementDiagram

Requirements, and what satisfies or verifies them.

```mermaid
requirementDiagram
  requirement login {
    id: 1
    text: Users can log in
    risk: high
    verifymethod: test
  }
  element auth {
    type: service
  }
  auth - satisfies -> login
```

### eventmodeling

How screens (`ui`), commands (`cmd`), events (`evt`) and read models (`rmo`) follow each other over time.

```mermaid
eventmodeling
  tf 01 ui Cart
  tf 02 cmd PlaceOrder
  tf 03 evt OrderPlaced
  tf 04 rmo OrderStatus ->> 03
```

### zenuml

A sequence diagram written like code, with nested calls.

```mermaid
zenuml
  title Log in
  Client->API.login() {
    DB.findUser()
    return token
  }
```

### agentflow

AI agents, their tasks, tools and decisions.

```mermaid
agentflow TB
  flow reviewer["Review agent"]
    read["Read diff"]@{ shape: task }
    lint["run_linter"]@{ shape: tool }
    ok["Clean?"]@{ shape: decision }
    read --> lint --> ok
  end
```

## Amounts and comparison

### sankey

How an amount splits and moves; rows are source, target, value.

```mermaid
sankey
  Visitors,Signed up,40
  Visitors,Left,60
  Signed up,Paid,10
  Signed up,Free,30
```

### radar

A few things scored on the same axes.

```mermaid
radar-beta
  axis speed["Speed"], cost["Cost"], docs["Docs"]
  curve a["Tool A"]{4, 2, 5}
  curve b["Tool B"]{3, 5, 3}
  max 5
```

### venn

What sets share.

```mermaid
venn-beta
  set FE["Frontend"]
  set BE["Backend"]
  union FE,BE["Full-stack"]
```

## Thinking and strategy

### ishikawa

The causes behind a problem (fishbone); the first line is the problem.

```mermaid
ishikawa-beta
  Slow page
    Server
      Slow query
    Client
      Large images
```

### cynefin

Sorting problems into clear, complicated, complex and chaotic.

```mermaid
cynefin-beta
  complex
    "New market"
  complicated
    "Database tuning"
  clear
    "Restart service"
  chaotic
    "Outage"
```

### wardley

Parts of a system by visibility to the user and maturity, each 0 to 1.

```mermaid
wardley-beta
  component Customer [0.95, 0.60]
  component Website [0.75, 0.55]
  component Hosting [0.30, 0.90]
  Customer -> Website
  Website -> Hosting
```

## Data and grammar

### json

The shape of a JSON value, as linked boxes.

```mermaid
json
{
  "service": "api",
  "db": { "host": "db.internal", "port": 5432 },
  "tags": ["a", "b"]
}
```

### yaml

The same, for YAML.

```mermaid
yaml
service: api
db:
  host: db.internal
  port: 5432
```

### railroad-ebnf

The paths through a grammar. Also `railroad-abnf`, `railroad-peg`, and `railroad` for sequence/choice functions.

```mermaid
railroad-ebnf
  number = [ "-" ] digit+ ;
  digit = "0" | "1" | "2" ;
```

## A diagram inside a node

A flowchart node or a state can hold a whole diagram of any type.

```mermaid
flowchart TD
  start([Request]) --> auth
  mermaid auth["Log in"] {
    sequenceDiagram
      Client->>API: password
      API-->>Client: token
  }
  auth --> app[App]
```
