# ARDA

Start with [the current handoff](context/START-HERE.md). Earlier ticket histories describe previous assignments and local releases. The founder resumed local project work on December 14. The main chat acts as CO and coordinates the team through Team Desk. Report results in this one visible chat. See the [active roster](tasks/engineering/active-roster.md) for the assignments.

When work uses dedicated department chats, the main agent in the technical team chat acts as CTO. Each company chat follows its assigned role in [TEAM.md](TEAM.md). The CO, CTO, CRO and CFO communicate directly with the founder. The founder also co-writes ARDA's scenario directly with the Scenario Writer. Production assignments, questions and updates continue through each specialist's lead and executive. The CO chairs the daily leadership discussion in the CO chat and records agreed decisions, owners and due dates there.

Use the Team Desk skill for team assignments, access planning, handoffs, and CTO questions. If the installed skill is unavailable, read [the project copy](plugins/team-desk/skills/team-desk/SKILL.md). The [role directory](plugins/team-desk/skills/team-desk/references/roles.md) defines each team lead, specialist, and intended resource scope.

Every project agent uses its profile name to find the appropriate skills in the [Team Desk role guide](plugins/team-desk/skills/team-desk/references/role-skills.md). Choose the skill that fits the assignment from the current session's catalog and follow its instructions.

All project agents use GPT-6.2-Astra with xhigh reasoning. Each profile lives in its team folder (`.codex/agents/`) at `.codex/agents/<team>/<role>.toml`. Use the reporting lines in TEAM.md. The CO assigns work to the CTO, CRO and CFO. Each executive owns departmental staffing, briefs the leads and reviews their results. In the current setup, CO consolidates these handoffs in the founder’s existing chat. Each lead briefs their own direct reports, sets the expected result and verification step, and checks delivery.

An agent returns questions, results and blockers to their immediate manager through the current assignment. The manager decides within their remit and escalates unresolved matters to their own manager. The responsible executive makes the departmental decision, coordinates with peer executives as needed and brings company-wide matters to the CO. Decisions return through the same managers to the requester. Record the decision, rationale, owner and verification step with the task. If delivery is pending, record that status until acknowledged. Respect the user's existing authorization and each service's actual permissions.

## Թիմերի աշխատանքն ու ժողովները

The founder authorizes C-level executives to form teams as departmental work requires. The December 14 instruction places these teams under CO in one visible chat. The executive identifies the responsible lead, first ticket and expected result, records the reporting line in TEAM.md and uses their team to carry out the work. This authority applies to new needs that arise after the initial staffing plan.

For product delivery, PMs own the backlog, priorities, dependencies and acceptance tracking across development, design, QA and operations. A PM routes each ticket through the receiving lead, who assigns one accountable implementer and verifies the result. Record the artifact and the acceptance evidence before closing the ticket. Executives decide routine delivery questions within their departments. The independent Legal Lead reports to the CO and accepts consultation requests from any C-level executive.

Հիմնադիրը որոշում է ընկերության առաջնահերթությունները և նոր պրոդուկտի ընտրությունը։ Յուրաքանչյուր թիմի լիդ հետևում է հանձնարարությունների պատասխանատուներին, ժամկետներին և արդյունքի ստուգմանը։ Աշխատակիցը խոչընդոտը գրանցում է իր անմիջական ղեկավարի մոտ և կարող է տեխնիկական օգնություն ստանալ «help agents» նախագծի **AGENT HELPER** չատից։ Հանձնարարությունը, որոշումը և արդյունքի ընդունումը մնում են անմիջական ղեկավարի գծում։

Ամենօրյա ժողովից առաջ լիդերն իրենց ղեկավարին ամփոփում են կատարվածը, բաց հարցը և մոտակա օրերի հաջորդ քայլը։ Կիրակի ընդհանուր (General) ժողովից առաջ յուրաքանչյուր թիմ պատրաստում է շաբաթվա ստուգված արդյունքներն ու բաց մնացած պարտավորությունները, հաջորդ շաբաթվա առաջարկվող առաջնահերթությունները, պատասխանատուներն ու ժամկետները։ CTO-ն, CRO-ն և CFO-ն իրենց ուղղության ամփոփումները բերում են CO-ին, որը վարում է քննարկումը հիմնադրի հետ։

## Կոդ գրելու ընդհանուր կանոններ

Բոլոր թիմերը բեքենդի ծառայությունները գրում են C#-ով։ Կանոնները վերաբերում են նաև օրինակներին, թեստերին և կոդի վերանայմանը։

- Օգտագործիր առարկայական անուններ․ օրինակ՝ `outstandingBalance` և `CalculateInvoiceTotal`։ C#-ում տիպերի և հանրային անդամների անունները գրիր PascalCase-ով, տեղական փոփոխականներինն ու պարամետրերինը՝ camelCase-ով։
- Յուրաքանչյուր մեթոդ թող լուծի մեկ հստակ խնդիր։ Բարդ պայմանը բացատրիր անունով, իսկ բիզնես կանոնները պահիր այնպիսի տեղում, որտեղ դրանք հեշտ է գտնել և թեստավորել։
- Սխալի հաղորդագրության մեջ նշիր՝ որ գործողությունը ձախողվեց։ Մեկնաբանությամբ բացատրիր որոշման պատճառը, երբ այն կոդից ակնհայտ չէ։
- Հետևիր նախագծի [.editorconfig](.editorconfig) ձևաչափին։ C# փոփոխություն հանձնելիս հավաքիր համապատասխան նախագիծը `dotnet build`-ով և գործարկիր փոփոխությանը վերաբերող առկա թեստերը `dotnet test`-ով։ Վերանայողը ստուգում է նաև՝ արդյոք անուններից և կատարման հերթականությունից հասկանալի է վարքագիծը։
