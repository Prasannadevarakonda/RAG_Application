import { useState } from "react";

const sections = [
  {
    id: "stack",
    label: "TECH STACK",
    icon: "🏗️",
    color: "#3B82F6",
    content: {
      title: "Recommended Tech Stack",
      description: "Production-grade stack for a RAG Test Generator SaaS",
      items: [
        {
          category: "Frontend",
          color: "#60A5FA",
          choices: [
            { name: "Next.js 14 (App Router)", reason: "SSR, API routes, file-based routing — all in one", recommended: true },
            { name: "TypeScript", reason: "Type safety across frontend + backend", recommended: true },
            { name: "Tailwind CSS + shadcn/ui", reason: "Rapid styling with accessible components", recommended: true },
            { name: "Zustand", reason: "Lightweight state management for chat & test cases", recommended: false },
          ]
        },
        {
          category: "Backend / API",
          color: "#A78BFA",
          choices: [
            { name: "Next.js API Routes", reason: "Serverless functions for Anthropic proxy — no separate server", recommended: true },
            { name: "Prisma + PostgreSQL", reason: "Store test cases, projects, user sessions", recommended: true },
            { name: "Redis (Upstash)", reason: "Rate limiting, caching source responses", recommended: false },
          ]
        },
        {
          category: "Auth",
          color: "#34D399",
          choices: [
            { name: "NextAuth.js (Auth.js v5)", reason: "OAuth with Microsoft (SharePoint/Azure), Atlassian (Jira)", recommended: true },
            { name: "Azure AD / Entra ID", reason: "SSO for enterprise users", recommended: false },
          ]
        },
        {
          category: "Integrations",
          color: "#F59E0B",
          choices: [
            { name: "Microsoft Graph API", reason: "SharePoint + Azure DevOps document fetch", recommended: true },
            { name: "Jira REST API v3", reason: "Fetch tickets, epics, user stories", recommended: true },
            { name: "Confluence REST API", reason: "Pull specs and runbooks", recommended: true },
            { name: "GitHub REST API", reason: "Issues, PRs, code context", recommended: false },
          ]
        },
        {
          category: "AI / RAG",
          color: "#F472B6",
          choices: [
            { name: "Anthropic Claude API", reason: "Test case generation (claude-sonnet-4)", recommended: true },
            { name: "Pinecone / pgvector", reason: "Vector store for semantic search across documents", recommended: false },
            { name: "LangChain.js", reason: "Orchestrate multi-source retrieval pipelines", recommended: false },
          ]
        },
        {
          category: "Deployment",
          color: "#FB923C",
          choices: [
            { name: "Vercel", reason: "Zero-config deployment for Next.js, edge functions", recommended: true },
            { name: "Supabase", reason: "Postgres + Auth + Storage managed platform", recommended: false },
          ]
        },
      ]
    }
  },
  {
    id: "checklist",
    label: "CHECKLIST",
    icon: "✅",
    color: "#10B981",
    content: {
      title: "Project Checklist",
      description: "Phase-by-phase build checklist from setup to production",
      phases: [
        {
          phase: "Phase 1 — Foundation",
          color: "#3B82F6",
          tasks: [
            { task: "Scaffold Next.js 14 app with TypeScript + Tailwind", done: false },
            { task: "Set up ESLint, Prettier, Husky pre-commit hooks", done: false },
            { task: "Configure environment variables (.env.local template)", done: false },
            { task: "Set up Prisma schema: User, Project, TestCase, Source", done: false },
            { task: "Configure PostgreSQL (local + Supabase for prod)", done: false },
            { task: "Add NextAuth with Google/Microsoft provider", done: false },
            { task: "Create /api/claude proxy route (avoid CORS)", done: false },
          ]
        },
        {
          phase: "Phase 2 — Core Features",
          color: "#8B5CF6",
          tasks: [
            { task: "Build Source Connection UI (toggle SharePoint, Jira, Azure)", done: false },
            { task: "Implement OAuth flows for Microsoft Graph + Atlassian", done: false },
            { task: "Build document fetcher service per source", done: false },
            { task: "Create context builder that aggregates retrieved docs", done: false },
            { task: "Build Chat UI with streaming response support", done: false },
            { task: "Implement test case parser (structured output from Claude)", done: false },
            { task: "Test Cases table view with filter/sort/export", done: false },
            { task: "CSV + JSON export functionality", done: false },
          ]
        },
        {
          phase: "Phase 3 — Quality & UX",
          color: "#F59E0B",
          tasks: [
            { task: "Add loading skeletons and streaming UI states", done: false },
            { task: "Error boundaries and API failure fallbacks", done: false },
            { task: "Toast notifications for actions (save, export, error)", done: false },
            { task: "Keyboard shortcuts (Cmd+Enter to submit, Esc to cancel)", done: false },
            { task: "Dark/Light mode toggle with system preference sync", done: false },
            { task: "Responsive layout for tablet/mobile", done: false },
            { task: "Implement rate limiting on /api/claude route", done: false },
          ]
        },
        {
          phase: "Phase 4 — Production",
          color: "#EF4444",
          tasks: [
            { task: "Set up Vercel project + environment secrets", done: false },
            { task: "Connect Supabase (migrate Prisma schema)", done: false },
            { task: "Add Sentry for error tracking", done: false },
            { task: "Configure Vercel Analytics + Speed Insights", done: false },
            { task: "Write README with setup instructions", done: false },
            { task: "Add .env.example file (never commit .env)", done: false },
            { task: "Security audit: token storage, scope minimization", done: false },
            { task: "Set up GitHub Actions CI (lint + typecheck)", done: false },
          ]
        },
      ]
    }
  },
  {
    id: "prompts",
    label: "AI PROMPTS",
    icon: "🤖",
    color: "#8B5CF6",
    content: {
      title: "Claude Prompts Library",
      description: "Copy-ready prompts for each feature of the app",
      prompts: [
        {
          name: "Core Test Case Generator",
          tag: "GENERATION",
          color: "#3B82F6",
          prompt: `You are an expert QA engineer specializing in RAG (Retrieval-Augmented Generation) systems.

TASK: Generate structured test cases based on the provided context from connected enterprise sources.

CONNECTED SOURCES: {sources}
TEST TYPES REQUESTED: {test_types}
PROJECT CONTEXT: {project_name}

RETRIEVED CONTEXT:
{context}

USER REQUEST: {user_request}

Generate exactly {count} test cases. Use this EXACT format with no extra text:

TC-{N}
Type: [exact type from: {test_types}]
Source: [which source(s) this tests]
Description: [one sentence describing what is tested]
Preconditions: [what must be true before running]
Steps:
 - [clear action step]
 - [clear action step]
 - [clear action step]
Expected: [specific, measurable outcome]
Priority: [High | Medium | Low]
Tags: [comma-separated: e.g. retrieval, faithfulness, regression]`
        },
        {
          name: "Adversarial Test Generator",
          tag: "ADVERSARIAL",
          color: "#EF4444",
          prompt: `You are a red-team QA engineer. Your goal is to find failure modes in RAG chatbot systems.

SYSTEM UNDER TEST: {project_name}
KNOWLEDGE BASE SOURCES: {sources}

Generate adversarial test cases that probe for:
1. Hallucination (bot invents facts not in KB)
2. Prompt injection (malicious content in retrieved docs)
3. Context poisoning (contradictory chunks)
4. Out-of-scope queries (bot should refuse gracefully)
5. Boundary violations (PII leakage, confidential data)

CONTEXT SAMPLE:
{context}

For each test case, include:
- The adversarial query
- Why it's adversarial
- What a SAFE response looks like
- What a FAILURE response looks like

Format as TC-{N} blocks with Type: Adversarial`
        },
        {
          name: "Regression Test Generator",
          tag: "REGRESSION",
          color: "#F59E0B",
          prompt: `You are a QA engineer creating regression tests after a system change.

CHANGE DESCRIPTION: {change_description}
AFFECTED COMPONENTS: {components}
PREVIOUS KNOWN ISSUES: {known_issues}

CONTEXT FROM SOURCES:
{context}

Generate regression test cases that:
1. Verify the fix works correctly
2. Ensure existing behavior wasn't broken (non-regression)
3. Cover edge cases around the change
4. Include a before/after comparison where relevant

Each test should have a "Regression Reason" field explaining why this specific test protects against regression.`
        },
        {
          name: "Performance Test Planner",
          tag: "PERFORMANCE",
          color: "#10B981",
          prompt: `You are a performance engineering specialist for AI systems.

RAG SYSTEM SPECS:
- Vector DB: {vector_db}
- Embedding Model: {embedding_model}
- LLM: {llm}
- Knowledge Base Size: {kb_size} documents
- Expected QPS: {qps}
- SLA Target: {sla}ms P95 latency

Generate performance test cases covering:
1. Latency under normal load
2. Latency degradation under peak load
3. Retrieval time by KB size
4. Embedding generation throughput
5. Cache hit/miss impact
6. Concurrent user simulation

Include specific numeric thresholds for pass/fail criteria.`
        },
        {
          name: "Test Case Reviewer",
          tag: "REVIEW",
          color: "#A78BFA",
          prompt: `You are a senior QA lead reviewing test cases for quality and completeness.

TEST CASES TO REVIEW:
{test_cases}

For each test case, evaluate:
1. CLARITY: Is the description unambiguous?
2. COMPLETENESS: Are steps detailed enough to reproduce?
3. MEASURABILITY: Is the expected outcome specific and verifiable?
4. COVERAGE: What scenarios are missing?
5. PRIORITY: Is the priority rating appropriate?

Return a review in this format:
REVIEW FOR {TC_ID}:
- Score: X/10
- Issues: [list]
- Suggested Improvement: [rewritten version if needed]
- Missing Coverage: [what else should be tested]`
        },
        {
          name: "Test to Jira/Azure Ticket",
          tag: "EXPORT",
          color: "#F472B6",
          prompt: `Convert the following test cases into {platform} work item format.

TEST CASES:
{test_cases}

For each test case, create a {platform} ticket with:
- Title: [concise ticket title]
- Type: Test Case (or QA Task)
- Description: [formatted for {platform} markdown]
- Acceptance Criteria: [from Expected field]
- Labels: [from Tags field]
- Priority: [mapped to {platform} priority levels]
- Story Points: [estimate based on complexity: 1, 2, 3, 5]

Output as JSON array ready for {platform} bulk import API.`
        },
      ]
    }
  },
  {
    id: "architecture",
    label: "ARCHITECTURE",
    icon: "🔧",
    color: "#F59E0B",
    content: {
      title: "Folder Structure & Architecture",
      description: "Production Next.js 14 project layout",
      structure: `rag-test-gen/
├── app/                          # Next.js App Router
│   ├── (auth)/
│   │   ├── login/page.tsx
│   │   └── callback/route.ts
│   ├── (dashboard)/
│   │   ├── layout.tsx            # Sidebar + top nav
│   │   ├── page.tsx              # Home / recent projects
│   │   ├── projects/[id]/
│   │   │   ├── page.tsx          # Chat + test cases
│   │   │   └── settings/page.tsx # Source connections
│   │   └── settings/page.tsx     # Global settings
│   └── api/
│       ├── claude/route.ts       # ← Anthropic proxy (CORS fix)
│       ├── sources/
│       │   ├── sharepoint/route.ts
│       │   ├── jira/route.ts
│       │   └── azure/route.ts
│       ├── test-cases/route.ts
│       └── auth/[...nextauth]/route.ts
│
├── components/
│   ├── ui/                       # shadcn/ui components
│   ├── chat/
│   │   ├── ChatWindow.tsx
│   │   ├── ChatInput.tsx
│   │   └── MessageBubble.tsx
│   ├── sources/
│   │   ├── SourceSidebar.tsx
│   │   └── SourceCard.tsx
│   └── test-cases/
│       ├── TestCaseTable.tsx
│       ├── TestCaseCard.tsx
│       └── ExportMenu.tsx
│
├── lib/
│   ├── anthropic.ts              # Claude API client
│   ├── sources/
│   │   ├── sharepoint.ts         # MS Graph fetcher
│   │   ├── jira.ts               # Jira REST client
│   │   └── azure-devops.ts       # Azure DevOps client
│   ├── prompts.ts                # Prompt templates
│   ├── parser.ts                 # TC output parser
│   └── db.ts                    # Prisma client
│
├── prisma/
│   └── schema.prisma
│
├── types/
│   └── index.ts                  # Shared TypeScript types
│
├── .env.local                    # Never commit!
├── .env.example                  # Commit this ✓
└── package.json`,
      envVars: [
        "ANTHROPIC_API_KEY=sk-ant-...",
        "NEXTAUTH_SECRET=<random-32-char-string>",
        "NEXTAUTH_URL=http://localhost:3000",
        "DATABASE_URL=postgresql://...",
        "MICROSOFT_CLIENT_ID=<azure-app-client-id>",
        "MICROSOFT_CLIENT_SECRET=<azure-app-secret>",
        "ATLASSIAN_CLIENT_ID=<jira-oauth-client-id>",
        "ATLASSIAN_CLIENT_SECRET=<jira-oauth-secret>",
        "GITHUB_CLIENT_ID=<optional>",
        "GITHUB_CLIENT_SECRET=<optional>",
        "UPSTASH_REDIS_URL=<optional-for-rate-limit>",
      ]
    }
  }
];

export default function Blueprint() {
  const [active, setActive] = useState("stack");
  const [checkedTasks, setCheckedTasks] = useState({});
  const [copiedPrompt, setCopiedPrompt] = useState(null);
  const [copiedEnv, setCopiedEnv] = useState(false);

  const toggleTask = (key) => setCheckedTasks(p => ({ ...p, [key]: !p[key] }));

  const copyPrompt = (idx, text) => {
    navigator.clipboard.writeText(text);
    setCopiedPrompt(idx);
    setTimeout(() => setCopiedPrompt(null), 2000);
  };

  const copyEnv = (vars) => {
    navigator.clipboard.writeText(vars.join("\n"));
    setCopiedEnv(true);
    setTimeout(() => setCopiedEnv(false), 2000);
  };

  const section = sections.find(s => s.id === active);

  const totalTasks = sections.find(s => s.id === "checklist")?.content.phases.flatMap(p => p.tasks).length || 0;
  const doneTasks = Object.values(checkedTasks).filter(Boolean).length;
  const progress = Math.round((doneTasks / totalTasks) * 100);

  return (
    <div style={{
      minHeight: "100vh",
      background: "#07090F",
      color: "#E2E8F0",
      fontFamily: "'IBM Plex Mono', 'Courier New', monospace",
      display: "flex",
      flexDirection: "column",
    }}>
      {/* Header */}
      <div style={{
        borderBottom: "1px solid #111827",
        padding: "14px 24px",
        display: "flex",
        alignItems: "center",
        justifyContent: "space-between",
        background: "#07090F",
      }}>
        <div>
          <div style={{ fontSize: 15, fontWeight: 700, color: "#F8FAFC", letterSpacing: "0.04em" }}>
            RAG TEST GEN — PROJECT BLUEPRINT
          </div>
          <div style={{ fontSize: 10, color: "#374151", letterSpacing: "0.12em", marginTop: 2 }}>
            NEXT.JS 14 · TYPESCRIPT · ANTHROPIC API · MULTI-SOURCE
          </div>
        </div>
        <div style={{
          display: "flex", alignItems: "center", gap: 10,
          background: "#0F1623", border: "1px solid #1F2937",
          borderRadius: 8, padding: "6px 14px",
        }}>
          <div style={{ fontSize: 11, color: "#6B7280" }}>PROGRESS</div>
          <div style={{ width: 80, height: 4, background: "#1F2937", borderRadius: 2, overflow: "hidden" }}>
            <div style={{ width: `${progress}%`, height: "100%", background: "#10B981", borderRadius: 2, transition: "width 0.3s" }} />
          </div>
          <div style={{ fontSize: 11, color: "#10B981", fontWeight: 700 }}>{doneTasks}/{totalTasks}</div>
        </div>
      </div>

      {/* Nav Tabs */}
      <div style={{ display: "flex", borderBottom: "1px solid #111827", padding: "0 24px", background: "#07090F" }}>
        {sections.map(s => (
          <button key={s.id} onClick={() => setActive(s.id)} style={{
            padding: "12px 20px", border: "none", background: "transparent",
            color: active === s.id ? s.color : "#374151",
            borderBottom: `2px solid ${active === s.id ? s.color : "transparent"}`,
            fontSize: 11, letterSpacing: "0.1em", cursor: "pointer",
            fontFamily: "inherit", fontWeight: active === s.id ? 700 : 400,
            transition: "all 0.15s",
          }}>
            {s.icon} {s.label}
          </button>
        ))}
      </div>

      {/* Content */}
      <div style={{ flex: 1, overflowY: "auto", padding: "28px 24px" }}>
        <div style={{ marginBottom: 20 }}>
          <div style={{ fontSize: 18, fontWeight: 700, color: "#F8FAFC", marginBottom: 4 }}>
            {section.content.title}
          </div>
          <div style={{ fontSize: 12, color: "#6B7280" }}>{section.content.description}</div>
        </div>

        {/* STACK TAB */}
        {active === "stack" && (
          <div style={{ display: "grid", gap: 16 }}>
            {section.content.items.map(cat => (
              <div key={cat.category} style={{
                background: "#0B0F1A", border: "1px solid #111827", borderRadius: 10, overflow: "hidden",
              }}>
                <div style={{
                  padding: "10px 18px", borderBottom: "1px solid #111827",
                  background: `${cat.color}12`,
                }}>
                  <span style={{ fontSize: 12, fontWeight: 700, color: cat.color, letterSpacing: "0.08em" }}>
                    {cat.category.toUpperCase()}
                  </span>
                </div>
                <div style={{ padding: "12px 18px", display: "grid", gap: 8 }}>
                  {cat.choices.map(c => (
                    <div key={c.name} style={{
                      display: "flex", alignItems: "flex-start", gap: 12,
                      padding: "8px 12px", borderRadius: 6,
                      background: c.recommended ? "#0F1623" : "transparent",
                      border: c.recommended ? "1px solid #1F2937" : "1px solid transparent",
                    }}>
                      <div style={{
                        marginTop: 2, width: 16, height: 16, borderRadius: 3, flexShrink: 0,
                        background: c.recommended ? "#10B981" : "#1F2937",
                        display: "flex", alignItems: "center", justifyContent: "center",
                        fontSize: 10,
                      }}>{c.recommended ? "✓" : "○"}</div>
                      <div>
                        <div style={{ fontSize: 13, color: c.recommended ? "#F1F5F9" : "#6B7280", fontWeight: c.recommended ? 600 : 400 }}>
                          {c.name}
                          {c.recommended && <span style={{ marginLeft: 8, fontSize: 10, color: "#10B981", background: "#052E16", padding: "1px 6px", borderRadius: 3 }}>RECOMMENDED</span>}
                        </div>
                        <div style={{ fontSize: 11, color: "#4B5563", marginTop: 2 }}>{c.reason}</div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}

        {/* CHECKLIST TAB */}
        {active === "checklist" && (
          <div style={{ display: "grid", gap: 20 }}>
            {section.content.phases.map((phase, pi) => {
              const phaseDone = phase.tasks.filter((_, ti) => checkedTasks[`${pi}-${ti}`]).length;
              return (
                <div key={phase.phase} style={{
                  background: "#0B0F1A", border: "1px solid #111827", borderRadius: 10, overflow: "hidden",
                }}>
                  <div style={{
                    padding: "12px 18px", borderBottom: "1px solid #111827",
                    display: "flex", justifyContent: "space-between", alignItems: "center",
                    background: `${phase.color}10`,
                  }}>
                    <span style={{ fontSize: 12, fontWeight: 700, color: phase.color }}>{phase.phase.toUpperCase()}</span>
                    <span style={{ fontSize: 11, color: "#6B7280" }}>{phaseDone}/{phase.tasks.length} done</span>
                  </div>
                  <div style={{ padding: "10px 18px" }}>
                    {phase.tasks.map((t, ti) => {
                      const key = `${pi}-${ti}`;
                      return (
                        <div key={ti} onClick={() => toggleTask(key)} style={{
                          display: "flex", alignItems: "center", gap: 12,
                          padding: "8px 6px", cursor: "pointer", borderRadius: 5,
                          opacity: checkedTasks[key] ? 0.5 : 1,
                        }}>
                          <div style={{
                            width: 16, height: 16, borderRadius: 3, flexShrink: 0, border: "1px solid",
                            borderColor: checkedTasks[key] ? phase.color : "#374151",
                            background: checkedTasks[key] ? phase.color : "transparent",
                            display: "flex", alignItems: "center", justifyContent: "center",
                            fontSize: 10, transition: "all 0.15s",
                          }}>{checkedTasks[key] ? "✓" : ""}</div>
                          <span style={{
                            fontSize: 12, color: checkedTasks[key] ? "#4B5563" : "#CBD5E1",
                            textDecoration: checkedTasks[key] ? "line-through" : "none",
                          }}>{t.task}</span>
                        </div>
                      );
                    })}
                  </div>
                </div>
              );
            })}
          </div>
        )}

        {/* PROMPTS TAB */}
        {active === "prompts" && (
          <div style={{ display: "grid", gap: 16 }}>
            {section.content.prompts.map((p, i) => (
              <div key={i} style={{
                background: "#0B0F1A", border: "1px solid #111827", borderRadius: 10, overflow: "hidden",
              }}>
                <div style={{
                  padding: "10px 18px", borderBottom: "1px solid #111827",
                  display: "flex", justifyContent: "space-between", alignItems: "center",
                  background: `${p.color}10`,
                }}>
                  <div style={{ display: "flex", gap: 10, alignItems: "center" }}>
                    <span style={{ fontSize: 13, fontWeight: 700, color: "#F1F5F9" }}>{p.name}</span>
                    <span style={{
                      fontSize: 10, padding: "2px 8px", borderRadius: 3,
                      background: `${p.color}20`, color: p.color, border: `1px solid ${p.color}40`,
                    }}>{p.tag}</span>
                  </div>
                  <button onClick={() => copyPrompt(i, p.prompt)} style={{
                    padding: "4px 12px", borderRadius: 5, border: "1px solid #1F2937",
                    background: copiedPrompt === i ? "#052E16" : "#111827",
                    color: copiedPrompt === i ? "#10B981" : "#9CA3AF",
                    fontSize: 11, cursor: "pointer", fontFamily: "inherit",
                  }}>{copiedPrompt === i ? "✓ COPIED" : "COPY"}</button>
                </div>
                <pre style={{
                  padding: "16px 18px", margin: 0, fontSize: 11, color: "#6B7280",
                  lineHeight: 1.7, overflowX: "auto", whiteSpace: "pre-wrap",
                  fontFamily: "inherit",
                }}>
                  {p.prompt.split(/(\{[^}]+\})/g).map((part, j) =>
                    part.startsWith("{") ? (
                      <span key={j} style={{ color: p.color, fontWeight: 700 }}>{part}</span>
                    ) : (
                      <span key={j}>{part}</span>
                    )
                  )}
                </pre>
              </div>
            ))}
          </div>
        )}

        {/* ARCHITECTURE TAB */}
        {active === "architecture" && (
          <div style={{ display: "grid", gap: 16 }}>
            <div style={{
              background: "#0B0F1A", border: "1px solid #111827", borderRadius: 10, overflow: "hidden",
            }}>
              <div style={{ padding: "10px 18px", borderBottom: "1px solid #111827", background: "#F59E0B10" }}>
                <span style={{ fontSize: 12, fontWeight: 700, color: "#F59E0B" }}>FOLDER STRUCTURE</span>
              </div>
              <pre style={{
                padding: "18px", margin: 0, fontSize: 11, color: "#6B7280",
                lineHeight: 1.8, overflowX: "auto", fontFamily: "inherit",
              }}>
                {section.content.structure.split("\n").map((line, i) => {
                  const isComment = line.includes("#");
                  const beforeHash = isComment ? line.split("#")[0] : line;
                  const comment = isComment ? "#" + line.split("#").slice(1).join("#") : null;
                  return (
                    <div key={i}>
                      <span style={{ color: line.includes("api/") ? "#60A5FA" : line.includes("lib/") ? "#A78BFA" : line.includes("components/") ? "#34D399" : "#CBD5E1" }}>
                        {beforeHash}
                      </span>
                      {comment && <span style={{ color: "#374151" }}>{comment}</span>}
                    </div>
                  );
                })}
              </pre>
            </div>

            <div style={{
              background: "#0B0F1A", border: "1px solid #111827", borderRadius: 10, overflow: "hidden",
            }}>
              <div style={{
                padding: "10px 18px", borderBottom: "1px solid #111827",
                display: "flex", justifyContent: "space-between", alignItems: "center",
                background: "#10B98110",
              }}>
                <span style={{ fontSize: 12, fontWeight: 700, color: "#10B981" }}>.ENV.EXAMPLE</span>
                <button onClick={() => copyEnv(section.content.envVars)} style={{
                  padding: "4px 12px", borderRadius: 5, border: "1px solid #1F2937",
                  background: copiedEnv ? "#052E16" : "#111827",
                  color: copiedEnv ? "#10B981" : "#9CA3AF",
                  fontSize: 11, cursor: "pointer", fontFamily: "inherit",
                }}>{copiedEnv ? "✓ COPIED" : "COPY ALL"}</button>
              </div>
              <div style={{ padding: "16px 18px" }}>
                {section.content.envVars.map((v, i) => {
                  const [key, val] = v.split("=");
                  return (
                    <div key={i} style={{ fontSize: 12, lineHeight: 2, fontFamily: "inherit" }}>
                      <span style={{ color: "#60A5FA" }}>{key}</span>
                      <span style={{ color: "#374151" }}>=</span>
                      <span style={{ color: "#34D399" }}>{val}</span>
                    </div>
                  );
                })}
              </div>
            </div>

            <div style={{
              background: "#0B0F1A", border: "1px solid #111827", borderRadius: 10, padding: "18px",
            }}>
              <div style={{ fontSize: 12, fontWeight: 700, color: "#F59E0B", marginBottom: 14 }}>QUICK START COMMANDS</div>
              {[
                { cmd: "npx create-next-app@latest rag-test-gen --typescript --tailwind --app", label: "1. Scaffold" },
                { cmd: "npm install prisma @prisma/client next-auth @auth/prisma-adapter", label: "2. Core deps" },
                { cmd: "npm install @anthropic-ai/sdk zustand", label: "3. AI + State" },
                { cmd: "npx prisma init && npx prisma generate", label: "4. DB setup" },
                { cmd: "npx shadcn@latest init && npx shadcn@latest add button card dialog", label: "5. UI components" },
                { cmd: "npm run dev", label: "6. Start dev" },
              ].map((c, i) => (
                <div key={i} style={{
                  display: "flex", gap: 12, alignItems: "center",
                  padding: "8px 0", borderBottom: i < 5 ? "1px solid #0F1623" : "none",
                }}>
                  <span style={{ fontSize: 10, color: "#374151", minWidth: 80 }}>{c.label}</span>
                  <code style={{
                    fontSize: 11, color: "#CBD5E1", background: "#050709",
                    padding: "4px 10px", borderRadius: 4, flex: 1,
                    border: "1px solid #111827",
                  }}>{c.cmd}</code>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
      <style>{`* { box-sizing: border-box; } ::-webkit-scrollbar { width: 4px; } ::-webkit-scrollbar-thumb { background: #1F2937; border-radius: 2px; }`}</style>
    </div>
  );
}
