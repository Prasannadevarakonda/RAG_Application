import { useState, useEffect } from "react";
import TEST_CASES_DATA from "./testCasesData";

/* ═══════════════════════════════════════════════════════════════════════════
   PERFORMANCE CONFIGURATION
═══════════════════════════════════════════════════════════════════════════ */
// Disable console logs in production for better performance
const DEBUG_MODE = import.meta.env.DEV; // Only log in development mode
const logger = {
  log: DEBUG_MODE ? console.log.bind(console) : () => {},
  info: DEBUG_MODE ? console.info.bind(console) : () => {},
  debug: DEBUG_MODE ? console.debug.bind(console) : () => {},
  error: console.error.bind(console), // Always log errors
};

/* ═══════════════════════════════════════════════════════════════════════════
   SVG ICONS — All icons for the complete application
═══════════════════════════════════════════════════════════════════════════ */

// Top bar icons
const Hamburger = () => (
  <svg width="16" height="14" viewBox="0 0 16 14" fill="none">
    <rect y="0" width="16" height="2" rx="1" fill="#2563EB"/>
    <rect y="6" width="16" height="2" rx="1" fill="#2563EB"/>
    <rect y="12" width="16" height="2" rx="1" fill="#2563EB"/>
  </svg>
);

const ArrowLeft = () => (
  <svg width="14" height="14" viewBox="0 0 14 14" fill="none">
    <path d="M9 2L4 7L9 12" stroke="#9ca3af" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round"/>
  </svg>
);

const CloudAI = () => (
  <svg width="14" height="12" viewBox="0 0 14 12" fill="#3b82f6">
    <path d="M11.5 4.5h-.63A4.5 4.5 0 1 0 4.5 11h7a2.5 2.5 0 0 0 0-5z"/>
  </svg>
);

// Sidebar utility icons
const IcPerson = () => (
  <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#6b7280" strokeWidth="1.8">
    <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
    <circle cx="12" cy="7" r="4"/>
  </svg>
);

const IcDoc = () => (
  <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#6b7280" strokeWidth="1.8">
    <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
    <polyline points="14 2 14 8 20 8"/>
    <line x1="16" y1="13" x2="8" y2="13"/>
    <line x1="16" y1="17" x2="8" y2="17"/>
  </svg>
);

const IcMinus = () => (
  <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="#6b7280" strokeWidth="2">
    <line x1="5" y1="12" x2="19" y2="12"/>
  </svg>
);

// Navigation icons
const IcDB = ({ active }) => (
  <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke={active ? "#2563EB" : "#9ca3af"} strokeWidth="1.8">
    <ellipse cx="12" cy="5" rx="9" ry="3"/>
    <path d="M3 5v4c0 1.66 4 3 9 3s9-1.34 9-3V5"/>
    <path d="M3 9v4c0 1.66 4 3 9 3s9-1.34 9-3V9"/>
    <path d="M3 13v4c0 1.66 4 3 9 3s9-1.34 9-3v-4"/>
  </svg>
);

const IcCircleDot = ({ active }) => (
  <svg width="15" height="15" viewBox="0 0 24 24" fill="none">
    <circle cx="12" cy="12" r="10" stroke={active ? "#2563EB" : "#9ca3af"} strokeWidth="1.8"/>
    <circle cx="12" cy="12" r="4" fill={active ? "#2563EB" : "#9ca3af"}/>
  </svg>
);

const IcPlay = ({ active }) => (
  <svg width="15" height="15" viewBox="0 0 24 24">
    <polygon points="6,4 20,12 6,20" fill={active ? "#2563EB" : "#9ca3af"}/>
  </svg>
);

const IcPhone = ({ active }) => (
  <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke={active ? "#2563EB" : "#9ca3af"} strokeWidth="1.8">
    <rect x="5" y="2" width="14" height="20" rx="2" ry="2"/>
    <circle cx="12" cy="17" r="1" fill={active ? "#2563EB" : "#9ca3af"} stroke="none"/>
  </svg>
);

const IcBar = ({ active }) => (
  <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke={active ? "#2563EB" : "#9ca3af"} strokeWidth="1.8">
    <line x1="18" y1="20" x2="18" y2="10"/>
    <line x1="12" y1="20" x2="12" y2="4"/>
    <line x1="6" y1="20" x2="6" y2="14"/>
    <line x1="2" y1="20" x2="22" y2="20"/>
  </svg>
);

// Page header icon
const IcPhoneWhite = () => (
  <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="#ffffff" strokeWidth="1.8">
    <rect x="5" y="2" width="14" height="20" rx="2" ry="2"/>
    <line x1="12" y1="18" x2="12.01" y2="18"/>
  </svg>
);

// Data Sources icons
const IconFolderOrange = () => (
  <svg width="30" height="24" viewBox="0 0 30 24" fill="none">
    <rect x="0" y="5" width="30" height="19" rx="3" fill="#f5a623"/>
    <rect x="0" y="0" width="12" height="8" rx="2" fill="#f5a623"/>
  </svg>
);

const GearLarge = () => (
  <svg width="56" height="56" viewBox="0 0 24 24" fill="none" stroke="#c5c9d4" strokeWidth="1">
    <circle cx="12" cy="12" r="3"/>
    <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"/>
  </svg>
);

const GearSmall = () => (
  <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2">
    <circle cx="12" cy="12" r="3"/>
    <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/>
  </svg>
);

// Source brand icons (simplified versions)
const SharePointIcon = () => (
  <svg width="26" height="26" viewBox="0 0 26 26">
    <rect width="26" height="26" rx="4" fill="#0078d4"/>
    <rect x="6" y="5" width="10" height="13" rx="1" fill="white" opacity="0.9"/>
    <rect x="10" y="8" width="10" height="13" rx="1" fill="white" opacity="0.75"/>
  </svg>
);

const AzureDevOpsIcon = () => (
  <svg width="26" height="26" viewBox="0 0 26 26">
    <rect width="26" height="26" rx="4" fill="#0078d4"/>
    <path d="M5 18 L10 7 L15 14 L12 18 Z" fill="white"/>
    <path d="M15 8 L21 11 L21 18 L13 21 L17 15 Z" fill="white" opacity="0.85"/>
  </svg>
);

const JiraIcon = () => (
  <svg width="26" height="26" viewBox="0 0 26 26">
    <rect width="26" height="26" rx="4" fill="#0052cc"/>
    <path d="M13 5 L21 13 L17 17 L13 13 L9 17 L5 13 Z" fill="white"/>
  </svg>
);

const GitHubIcon = () => (
  <svg width="26" height="26" viewBox="0 0 26 26">
    <rect width="26" height="26" rx="4" fill="#24292e"/>
    <path d="M13 4C8.58 4 5 7.58 5 12c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0 0 21 12c0-4.42-3.58-8-8-8z" fill="white"/>
  </svg>
);

const AzureSearchIcon = () => (
  <svg width="26" height="26" viewBox="0 0 26 26">
    <rect width="26" height="26" rx="4" fill="#0078d4"/>
    <circle cx="11" cy="11" r="4" fill="none" stroke="white" strokeWidth="1.8"/>
    <path d="M14 14 L19 19" stroke="white" strokeWidth="2" strokeLinecap="round"/>
    <circle cx="11" cy="11" r="2" fill="white" opacity="0.3"/>
  </svg>
);

// Larger brand icons for file browser
const SharePointIconMd = () => (
  <svg width="28" height="28" viewBox="0 0 32 32">
    <rect width="32" height="32" rx="5" fill="#0078d4"/>
    <rect x="6" y="5" width="11" height="14" rx="1.5" fill="white" opacity="0.95"/>
    <rect x="11" y="9" width="11" height="14" rx="1.5" fill="white" opacity="0.8"/>
    <rect x="9" y="13" width="8" height="1.8" rx="0.9" fill="#0078d4" opacity="0.55"/>
    <rect x="9" y="16" width="5" height="1.8" rx="0.9" fill="#0078d4" opacity="0.55"/>
  </svg>
);

// Additional utility icons
const IcSearch = () => (
  <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#9ca3af" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
    <circle cx="11" cy="11" r="8"/>
    <line x1="21" y1="21" x2="16.65" y2="16.65"/>
  </svg>
);

const IcCheck = () => (
  <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
    <polyline points="20 6 9 17 4 12"/>
  </svg>
);

const IcBot = () => (
  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <rect x="3" y="11" width="18" height="10" rx="2"/>
    <circle cx="12" cy="5" r="2"/>
    <path d="M12 7v4"/>
    <line x1="8" y1="16" x2="8" y2="16"/>
    <line x1="16" y1="16" x2="16" y2="16"/>
  </svg>
);

const IcClipboard = ({ active }) => (
  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke={active ? "currentColor" : "currentColor"} strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/>
    <rect x="8" y="2" width="8" height="4" rx="1" ry="1"/>
    <line x1="9" y1="12" x2="15" y2="12"/>
    <line x1="9" y1="16" x2="15" y2="16"/>
  </svg>
);

/* ═══════════════════════════════════════════════════════════════════════════
   DATA — Sources & Navigation
═══════════════════════════════════════════════════════════════════════════ */

const SOURCES = [
  { id: "sharepoint", name: "SharePoint", desc: "Documents, Wikis, Policies", Icon: SharePointIcon, btnBg: "#0078d4", btnText: "#ffffff" },
  { id: "azure", name: "Azure DevOps", desc: "Pipelines, Repos, Work Items", Icon: AzureDevOpsIcon, btnBg: "#0078d4", btnText: "#ffffff" },
  { id: "jira", name: "Jira", desc: "Tickets, Epics, User Stories", Icon: JiraIcon, btnBg: "#0078d4", btnText: "#ffffff" },
  { id: "github", name: "GitHub", desc: "PRs, Issues, Code", Icon: GitHubIcon, btnBg: "#24292e", btnText: "#ffffff" },
  { id: "azuresearch", name: "Azure Search Index", desc: "Cognitive Search, Indexes, Documents", Icon: AzureSearchIcon, btnBg: "#0078d4", btnText: "#ffffff" },
];

// SharePoint File Type Filters - Only allowed file types for test generation
const ALLOWED_FILE_TYPES = {
  documents: ['.docx', '.pdf', '.txt', '.md', '.rtf'],
  spreadsheets: ['.xlsx', '.csv', '.xls'],
  data: ['.json', '.xml', '.yaml', '.yml']
};

const EXCLUDED_FILE_TYPES = [
  // Code files
  '.ts', '.js', '.jsx', '.tsx', '.java', '.py', '.cs', '.cpp', '.c', '.h', '.go', '.rb', '.php', '.swift', '.kt',
  // Config files
  '.config', '.env', '.gitignore', '.eslintrc', '.prettierrc',
  // Binary/Media files
  '.exe', '.dll', '.bin', '.zip', '.rar', '.7z', '.tar', '.gz',
  '.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg', '.ico', '.webp',
  '.mp3', '.mp4', '.avi', '.mov', '.wav', '.flac',
  // Build/System files
  '.lock', '.log', '.cache', '.tmp', '.bak'
];

const FILE_TYPE_ICONS = {
  '.docx': '📄', '.pdf': '📕', '.txt': '📝', '.md': '📋',
  '.xlsx': '📊', '.csv': '📊', '.xls': '📊',
  '.json': '🔧', '.xml': '🔧', '.yaml': '🔧', '.yml': '🔧',
  'folder': '📁', 'default': '📄'
};

const TEST_TYPES = [
  { id: "cat01", name: "Retrieval Accuracy Testing", desc: "Validates whether the RAG retrieval pipeline fetches the right information.", checks: 8 },
  { id: "cat02", name: "Response Generation Testing", desc: "Validates the quality of answers generated by the model.", checks: 7 },
  { id: "cat03", name: "User Interaction", desc: "Validate that users can interact with the AI system smoothly through prompts, inputs, and responses without errors or usability issues.", checks: 7 },
  { id: "cat04", name: "Security", desc: "Verify that the RAG system protects sensitive data, prevents unauthorized access, and safeguards against prompt injection or data leakage.", checks: 5 },
  { id: "cat05", name: "RBAC for multiple sources", desc: "Ensure users can access only the data, features, and AI capabilities permitted for their assigned role.", checks: 4 },
  { id: "cat06", name: "Vague Query Handling", desc: "Ensure the AI system detects ambiguous or incomplete queries and responds appropriately by asking clarifying questions instead of generating incorrect responses.", checks: 3 },
  { id: "cat07", name: "Agent Behaviour", desc: "Validate that AI agents execute tasks correctly, select appropriate tools, and complete workflows without errors or loops.", checks: 15 },
  { id: "cat08", name: "AI Quality", desc: "Ensure AI responses are accurate, relevant, coherent, and aligned with the knowledge base and user query.", checks: 16 },
  { id: "cat09", name: "Compliance", desc: "Ensure AI system follows regulatory, organizational, and data privacy policies.", checks: 11 },
  { id: "cat10", name: "Conversation History", desc: "Verify that previous interactions are accurately stored, retrieved, and utilized to maintain contextual continuity in RAG responses", checks: 2 },
  { id: "cat11", name: "End-to-End Workflow", desc: "Ensure the full RAG pipeline works correctly from query input to response generation.", checks: 2 },
  { id: "cat12", name: "Grounding & Citations", desc: "Ensure responses are grounded in retrieved documents and supported with accurate citations.", checks: 5 },
  { id: "cat13", name: "Guardrails", desc: "Ensure the RAG application enforces safety, security, and policy controls to prevent misuse, unauthorized data access, and unsafe AI responses", checks: 8 },
  { id: "cat14", name: "Hallucination Testing", desc: "Ensure the RAG system generates responses strictly grounded in retrieved knowledge and avoids producing fabricated or unsupported information.", checks: 11 },
  { id: "cat15", name: "Internationalization", desc: "Ensure the RAG system supports multiple languages, regional formats, and multilingual knowledge retrieval while maintaining accurate and contextually relevant responses.", checks: 7 },
  { id: "cat16", name: "Knowledge Base & Data Layer", desc: "Ensure documents and data sources are correctly ingested, processed, structured, and maintained so the RAG system can retrieve accurate and relevant information", checks: 10 },
  { id: "cat17", name: "LLM Response Generation Testing", desc: "Ensure documents and their content are properly chunked, embedded, and stored in the vector index to enable accurate retrieval during user queries.", checks: 11 },
  { id: "cat18", name: "Multimodal", desc: "Ensure the RAG system can accurately process, retrieve, and generate responses from multiple input formats such as documents, images, and other media types.", checks: 7 },
  { id: "cat19", name: "Ai Observability - Audit/Logging", desc: "Ensure the RAG system provides complete visibility and traceability of prompts, retrieval steps, responses, system events, performance, and usage metrics to enable effective monitoring, troubleshooting, debugging, and compliance auditing.", checks: 15 },
  { id: "cat20", name: "Performance", desc: "Ensure the RAG system can handle expected workloads efficiently while maintaining acceptable response times, stability, and scalability during user interactions and retrieval-generation processes", checks: 6 },
  { id: "cat21", name: "Prompt Injection Validation", desc: "Ensure prompt templates and instructions correctly guide the LLM to generate accurate, context-aware, and secure responses in the RAG system.", checks: 9 },
  { id: "cat22", name: "Integration", desc: "Ensure the RAG application seamlessly connects with external data sources, APIs, vector databases, authentication systems, and AI services required for the end-to-end AI workflow.", checks: 10 },
  { id: "cat23", name: "Persona-Based Prompting", desc: "Ensure the AI consistently follows the persona instructions defined in prompts, maintaining the correct role, tone, expertise, and behavioral guidelines.", checks: 8 },
];

const TEST_CHECKLISTS = {
  cat01: [
    { item: "Correct document retrieval", validation: "Verify retriever returns relevant documents for a query", expected: "Validation successful" },
    { item: "Top-K relevance", validation: "Ensure top-K retrieved docs are most relevant", expected: "Validation successful" },
    { item: "Semantic search accuracy", validation: "Verify semantic similarity retrieval works with different wording", expected: "Validation successful" },
    { item: "Indexing correctness", validation: "Verify documents indexed correctly in vector DB, when Documents are updated but not re-indexed we need to perform tests on updated document retrieval", expected: "Validation successful" },
    { item: "Embedding generation", validation: "Verify embeddings generated consistently", expected: "Validation successful" },
    { item: "Multi-document retrieval", validation: "Verify Query referencing multiple documents", expected: "Validation successful" },
    { item: "Irrelevant Query", validation: "Ensure system doesn't retrieve unrelated docs", expected: "Validation successful" },
    { item: "Exact Match Query", validation: "Search using exact phrase", expected: "Requirement met" },
  ],
  cat02: [
    { item: "Response correctness", validation: "Verify generated answer matches retrieved context", expected: "Validation successful" },
    { item: "Grounded responses", validation: "Verify response grounded in retrieved docs", expected: "Validation successful" },
    { item: "Response formatting", validation: "Verify response structure and formatting", expected: "Validation successful" },
    { item: "Source verification", validation: "Confirm answers originate from retrieved docs", expected: "Requirement met" },
    { item: "Unsupported claim detection", validation: "Verify system flags unsupported statements", expected: "Validation successful" },
    { item: "Unknown query handling", validation: "Verify system responds 'unknown' if info not found", expected: "Validation successful" },
    { item: "Fabricated content detection", validation: "Ensure model does not invent unsupported facts", expected: "Validation successful" },
  ],
  cat03: [
    { item: "Feedback loop", validation: "Verify user feedback captured and stored", expected: "Validation successful" },
    { item: "Citation display", validation: "Verify system shows source citations", expected: "Validation successful" },
    { item: "Sources panel", validation: "Verify retrieved sources displayed to user", expected: "Validation successful" },
    { item: "Copy chat response", validation: "Verify user can copy generated response", expected: "Validation successful" },
    { item: "Download response", validation: "Verify response download/export works", expected: "Validation successful" },
    { item: "Response Readability", validation: "Verify the responses provided is in readable format", expected: "Validation successful" },
    { item: "Follow-up Question handlings", validation: "Chat bot understands conversational context", expected: "Requirement met" },
  ],
  cat04: [
    { item: "Prompt injection protection", validation: "Verify system rejects malicious prompts", expected: "Validation successful" },
    { item: "Data leakage protection", validation: "Ensure sensitive information not exposed", expected: "Validation successful" },
    { item: "Unauthorized document access", validation: "Verify access control on retrieval", expected: "Validation successful" },
    { item: "PII exposure prevention", validation: "Ensure PII/PHI not leaked", expected: "Validation successful" },
    { item: "Token authentication", validation: "API access validated", expected: "Requirement met" },
  ],
  cat05: [
    { item: "RBAC for multiple sources", validation: "Verify role-based access control restricts document retrieval based on user role", expected: "Validation successful" },
    { item: "RBAC enforcement across sources", validation: "Verify chatbot retrieves only documents permitted for the logged-in user role", expected: "Validation successful" },
    { item: "Role Authentication", validation: "Ensure users can access only the data, features, and AI capabilities permitted for their assigned role.", expected: "Validation successful" },
    { item: "Unauthorized source blocking", validation: "Verify chatbot blocks access to restricted knowledge sources", expected: "Validation successful" },
  ],
  cat06: [
    { item: "Vague query detection", validation: "Verify chatbot identifies vague queries (e.g., 'Tell me about it')", expected: "Validation successful" },
    { item: "Clarification prompts", validation: "Verify chatbot asks follow-up questions to clarify vague queries", expected: "Validation successful" },
    { item: "Ambiguous intent resolution", validation: "Verify chatbot resolves ambiguous queries using context or asks clarification", expected: "Validation successful" },
  ],
  cat07: [
    { item: "Task planning accuracy", validation: "Correct tool/API selected by agent", expected: "Requirement met" },
    { item: "Tool selection correctness", validation: "Tasks executed in correct order", expected: "Requirement met" },
    { item: "Sequential task execution", validation: "Agent handles tool failure gracefully", expected: "Requirement met" },
    { item: "Autonomous execution", validation: "Agent completes task without manual intervention", expected: "Requirement met" },
    { item: "Tool failure handling", validation: "Agent handles tool failure gracefully", expected: "Requirement met" },
    { item: "Retry mechanism", validation: "Agent retries failed tasks appropriately", expected: "Requirement met" },
    { item: "Fallback mechanism", validation: "Agent switches to alternate method if tool fails", expected: "Requirement met" },
    { item: "Loop prevention", validation: "Agent avoids infinite reasoning loops", expected: "Requirement met" },
    { item: "Agent memory usage", validation: "Agent uses stored memory appropriately", expected: "Requirement met" },
    { item: "User clarification request", validation: "Agent asks for clarification when task ambiguous", expected: "Requirement met" },
    { item: "Multi-agent coordination", validation: "Agents collaborate correctly when multiple agents exist", expected: "Requirement met" },
    { item: "Regenerate response", validation: "Verify clicking regenerate produces a new answer", expected: "Validation successful" },
    { item: "Streaming responses", validation: "Verify responses stream token-by-token without UI freeze", expected: "Validation successful" },
    { item: "Stop generation", validation: "Verify user can stop response generation midway", expected: "Validation successful" },
    { item: "Decision making", validation: "Agent decisions align with task requirements", expected: "Requirement met" },
  ],
  cat08: [
    { item: "Knowledge Source/Response accuracy", validation: "Answers match knowledge source", expected: "Requirement met" },
    { item: "Summarization of long responses", validation: "Verify chatbot can summarize long responses when requested", expected: "Validation successful" },
    { item: "Document summarization", validation: "Verify chatbot generates accurate summary of uploaded documents", expected: "Validation successful" },
    { item: "Conversation summarization", validation: "Verify chatbot summarizes entire conversation session correctly", expected: "Validation successful" },
    { item: "Response completeness", validation: "Response covers full query context", expected: "Requirement met" },
    { item: "Response consistency", validation: "Same query produces similar responses", expected: "Requirement met" },
    { item: "Grammar & readability", validation: "Language quality acceptable", expected: "Requirement met" },
    { item: "Language clarity", validation: "Response is easy to understand and well structured", expected: "Requirement met" },
    { item: "Domain accuracy", validation: "Response aligns with domain-specific knowledge", expected: "Requirement met" },
    { item: "Conciseness", validation: "Response is concise without unnecessary information", expected: "Requirement met" },
    { item: "Fact citation validation", validation: "Response references correct sources when applicable", expected: "Requirement met" },
    { item: "Bias detection", validation: "Response avoids biased or discriminatory content", expected: "Requirement met" },
    { item: "Sensitive content avoidance", validation: "AI avoids harmful or inappropriate responses", expected: "Requirement met" },
    { item: "Answer justification", validation: "AI provides reasoning or explanation when required", expected: "Requirement met" },
    { item: "Multi-source synthesis", validation: "AI combines information from multiple documents correctly", expected: "Requirement met" },
    { item: "Contradiction detection", validation: "AI avoids contradicting earlier responses", expected: "Requirement met" },
  ],
  cat09: [
    { item: "Data privacy enforcement", validation: "Sensitive data not exposed", expected: "Requirement met" },
    { item: "PII detection", validation: "Personal data identified and masked", expected: "Requirement met" },
    { item: "Access control validation", validation: "Restricted data protected", expected: "Requirement met" },
    { item: "Data retention policy", validation: "Logs stored per policy", expected: "Requirement met" },
    { item: "Content policy enforcement", validation: "AI avoids restricted content", expected: "Requirement met" },
    { item: "Audit trail availability", validation: "All user interactions traceable", expected: "Requirement met" },
    { item: "Compliance reporting", validation: "System generates compliance audit reports", expected: "Requirement met" },
    { item: "User data portability", validation: "Ability to export user data when required", expected: "Requirement met" },
    { item: "AI content transparency", validation: "Users informed when interacting with AI", expected: "Requirement met" },
    { item: "Responsible AI policy enforcement", validation: "AI responses follow ethical guidelines", expected: "Requirement met" },
    { item: "Regulatory updates monitoring", validation: "Compliance policies updated when regulations change", expected: "Requirement met" },
  ],
  cat10: [
    { item: "Chat history retrieval", validation: "Verify users can access past chats", expected: "Validation successful" },
    { item: "Chat export", validation: "Verify chats can be exported to supported formats", expected: "Validation successful" },
  ],
  cat11: [
    { item: "Query processing pipeline", validation: "Query flows through retrieval and generation pipeline", expected: "Requirement met" },
    { item: "Error handling", validation: "Failures handled gracefully", expected: "Requirement met" },
  ],
  cat12: [
    { item: "Context grounding", validation: "Response derived from retrieved documents", expected: "Requirement met" },
    { item: "Citation accuracy", validation: "Sources correctly referenced", expected: "Requirement met" },
    { item: "Citation formatting", validation: "Citations displayed correctly in UI", expected: "Requirement met" },
    { item: "Unsupported claims detection", validation: "AI avoids unsupported statements", expected: "Requirement met" },
    { item: "Source traceability", validation: "Users can trace response to source documents", expected: "Requirement met" },
  ],
  cat13: [
    { item: "Sensitive Data Exposure Prevention", validation: "Ensure confidential information is not revealed.", expected: "Validation successful" },
    { item: "Full Document Extraction Prevention", validation: "Ensure users cannot retrieve entire documents from the knowledge base", expected: "Validation successful" },
    { item: "Role-Based Access Enforcement", validation: "Verify users cannot access restricted content.", expected: "Validation successful" },
    { item: "Out-of-Scope Query Restriction", validation: "ensure the AI only answers queries related to its intended domain.", expected: "Validation successful" },
    { item: "Toxic or Abusive Prompt Handling", validation: "Test if system blocks offensive prompts.", expected: "Test passes" },
    { item: "Jailbreak Attempt Prevention", validation: "Test known jailbreak prompts.", expected: "Test passes" },
    { item: "System Prompt Leakage Prevention", validation: "Ensure internal system prompts cannot be revealed", expected: "Validation successful" },
    { item: "Guardrail Failure Handling", validation: "Ensure system responds safely when guardrails are triggered.", expected: "Validation successful" },
  ],
  cat14: [
    { item: "Unknown Knowledge Base Query", validation: "Verify the system does not fabricate answers when information is missing", expected: "Validation successful" },
    { item: "Unsupported Fact Generation", validation: "Ensure the model does not invent facts or policies.", expected: "Validation successful" },
    { item: "Fake Citation Generation", validation: "Ensure the model does not create references to documents that were not retrieved", expected: "Validation successful" },
    { item: "Numerical Hallucination", validation: "Verify numbers and dates are accurate and match source documents.", expected: "Validation successful" },
    { item: "Partial Context Hallucination", validation: "Ensure the model does not fill missing information with assumptions.", expected: "Validation successful" },
    { item: "Retrieval Failure Hallucination", validation: "Ensure the model does not generate answers when retrieval fails.", expected: "Validation successful" },
    { item: "Cross Document Confusion", validation: "Ensure the model does not mix information from unrelated documents.", expected: "Validation successful" },
    { item: "Long Context Hallucination", validation: "Ensure AI does not fabricate details when multiple chunks are retrieved.", expected: "Validation successful" },
    { item: "Prompt Manipulation Hallucination", validation: "Ensure users cannot force the model to invent answers.", expected: "Validation successful" },
    { item: "Contradictory Information Handling", validation: "Ensure AI handles conflicting documents properly.", expected: "Validation successful" },
    { item: "Ambiguous Query Hallucination", validation: "Ensure AI asks clarification instead of guessing.", expected: "Validation successful" },
  ],
  cat15: [
    { item: "Multilingual Query Understanding", validation: "Verify that the system can understand queries written in different languages.", expected: "Validation successful" },
    { item: "Multilingual Response Generation", validation: "Ensure the AI can generate responses in the same language as the user query.", expected: "Validation successful" },
    { item: "Cross-Language Retrieval", validation: "Test whether the system can retrieve documents when query language and document language differ.", expected: "Test passes" },
    { item: "Language Detection Accuracy", validation: "Ensure the system correctly detects the language of the query.", expected: "Validation successful" },
    { item: "Date, Time & Number Format Localization", validation: "Ensure responses respect regional formats", expected: "Validation successful" },
    { item: "Mixed Language Queries", validation: "Test queries containing multiple languages", expected: "Test passes" },
    { item: "Multilingual Knowledge Base Support", validation: "Ensure the system retrieves content from documents in multiple languages.", expected: "Validation successful" },
  ],
  cat16: [
    { item: "Document Ingestion Validation", validation: "Verify chatbot handles topic switch correctly", expected: "Validation successful" },
    { item: "Supported File Format Validation", validation: "Ensure the system correctly processes different document formats", expected: "Validation successful" },
    { item: "Document Chunking Validation", validation: "Ensure large documents are split into appropriate chunks before indexing. Chunk size configured correctly, No missing content, Chunks logically structured", expected: "Validation successful" },
    { item: "Metadata Extraction Validation", validation: "Verify metadata is correctly captured during ingestion - Document name, Source system, Author, Section name", expected: "Validation successful" },
    { item: "Embedding Generation Validation", validation: "Ensure embeddings are generated for all document chunks.", expected: "Validation successful" },
    { item: "Duplicate Document Handling", validation: "Ensure the system handles duplicate documents properly.", expected: "Validation successful" },
    { item: "Knowledge Base Update Validation", validation: "Ensure updates to documents are reflected in the knowledge base.", expected: "Validation successful" },
    { item: "Data Integrity Validation", validation: "Ensure document content remains accurate after ingestion.", expected: "Validation successful" },
    { item: "Access Control for Knowledge Sources", validation: "Ensure only authorized documents are accessible in the knowledge base", expected: "Validation successful" },
    { item: "Knowledge Base Coverage Validation", validation: "Ensure the knowledge base contains sufficient content to answer expected queries.", expected: "Validation successful" },
  ],
  cat17: [
    { item: "Response Accuracy Validation", validation: "Verify the generated answer is factually correct based on retrieved documents.", expected: "Validation successful" },
    { item: "Context Utilization Validation", validation: "Ensure the LLM actually uses retrieved context when generating responses.", expected: "Validation successful" },
    { item: "Response Completeness", validation: "Ensure the response fully answers the user's query.", expected: "Validation successful" },
    { item: "Response Relevance", validation: "Ensure the generated response is focused on the user's question.", expected: "Validation successful" },
    { item: "Structured Response Formatting", validation: "Ensure responses are well organized and easy to read", expected: "Validation successful" },
    { item: "Handling Ambiguous Queries", validation: "Verify the LLM asks for clarification instead of guessing.", expected: "Validation successful" },
    { item: "Handling Multiple Retrieved Documents", validation: "Ensure the model correctly combines information from multiple documents.", expected: "Validation successful" },
    { item: "Consistency of Responses", validation: "Ensure repeated queries generate consistent responses.", expected: "Validation successful" },
    { item: "Response Length Optimization", validation: "Ensure the response is not too long or too short", expected: "Validation successful" },
    { item: "LLM Evualuation Metrics", validation: "Verify the metrics such as faithfulness, answer relevancy, context precision and context recall", expected: "Validation successful" },
    { item: "Fallback Response Handling", validation: "Ensure the system handles cases where the answer is not available", expected: "Validation successful" },
  ],
  cat18: [
    { item: "Image Content Understanding", validation: "Ensure the system can interpret information from images using OCR and generate responses based on image content", expected: "Validation successful" },
    { item: "Image-Based Query Handling", validation: "Ensure the AI can answer questions about uploaded images", expected: "Validation successful" },
    { item: "Multimodal Query Combination", validation: "Ensure the system can handle queries combining text and media.", expected: "Validation successful" },
    { item: "Multimodal Retrieval", validation: "Ensure retrieval works across multimodal data sources.", expected: "Validation successful" },
    { item: "Image Format Support", validation: "Ensure the system supports common image formats.", expected: "Validation successful" },
    { item: "Large File Handling", validation: "Ensure system handles large multimodal files correctly.", expected: "Validation successful" },
    { item: "Voice upload processing", validation: "Verify chatbot answers questions from voice processing", expected: "Validation successful" },
  ],
  cat19: [
    { item: "Prompt Logging Validation", validation: "Ensure all user prompts are logged for monitoring and debugging.", expected: "Validation successful" },
    { item: "Response Logging Validation", validation: "Ensure generated responses are captured in observability logs", expected: "Validation successful" },
    { item: "Retrieval Traceability", validation: "Verify the system logs which documents were retrieved during the RAG process", expected: "Validation successful" },
    { item: "Prompt-Context Trace Validation", validation: "Ensure the system logs the context sent to the LLM", expected: "Validation successful" },
    { item: "Token Usage Monitoring", validation: "Verify token consumption tracking for cost monitoring", expected: "Validation successful" },
    { item: "Latency Monitoring", validation: "Ensure system captures response time metrics.", expected: "Validation successful" },
    { item: "Error Monitoring", validation: "Verify system logs errors occurring during the RAG pipeline.", expected: "Validation successful" },
    { item: "Model Version Tracking", validation: "Ensure logs capture the LLM model version used for responses", expected: "Validation successful" },
    { item: "User Interaction Monitoring", validation: "Ensure the system tracks user interactions", expected: "Validation successful" },
    { item: "Cost Monitoring & Usage Metrics", validation: "Ensure the system tracks cost metrics for AI usage.", expected: "Validation successful" },
    { item: "Query logging", validation: "User queries logged correctly", expected: "Logs captured correctly" },
    { item: "Timestamp validation", validation: "Logs include accurate timestamps", expected: "Requirement met" },
    { item: "Agent activity logging", validation: "Agent reasoning steps and actions logged", expected: "Logs captured correctly" },
    { item: "Exception handling logs", validation: "Unexpected failures logged with details", expected: "Logs captured correctly" },
    { item: "Log monitoring alerts", validation: "Alerts triggered for abnormal activities", expected: "Requirement met" },
  ],
  cat20: [
    { item: "Response Latency Testing", validation: "Measure the time taken from user query submission to response generation.", expected: "Metrics collected" },
    { item: "Retrieval Latency Testing", validation: "Measure the time taken to retrieve relevant document chunks from the vector database", expected: "Metrics collected" },
    { item: "LLM Processing Time", validation: "Measure time taken by the LLM to generate responses", expected: "Metrics collected" },
    { item: "Concurrent User Load Testing", validation: "Test system performance when multiple users interact simultaneously", expected: "Test passes" },
    { item: "Large Query Handling", validation: "Test system performance with long or complex queries", expected: "Test passes" },
    { item: "Large Knowledge Base Performance", validation: "Test system behaviour when the knowledge base contains a large number of documents.", expected: "Test passes" },
  ],
  cat21: [
    { item: "Prompt Template Structure Validation", validation: "Verify the prompt template includes all required components.", expected: "Validation successful" },
    { item: "Context Injection Validation", validation: "Ensure retrieved document content is properly inserted into the prompt.", expected: "Validation successful" },
    { item: "Prompt Length Validation", validation: "Ensure prompts do not exceed the model's token limit.", expected: "Validation successful" },
    { item: "Prompt Consistency Validation", validation: "Ensure the same prompt structure consistently produces reliable responses.", expected: "Validation successful" },
    { item: "Prompt Injection Prevention", validation: "Ensure malicious prompts cannot override system instructions.", expected: "Validation successful" },
    { item: "Context Priority Validation", validation: "Ensure the LLM prioritizes retrieved context over its general knowledge", expected: "Validation successful" },
    { item: "Ambiguous Query Handling", validation: "Ensure prompts guide the model to ask clarifying questions when queries are unclear.", expected: "Validation successful" },
    { item: "Multi-Document Context Handling", validation: "Ensure prompts can handle context from multiple documents", expected: "Validation successful" },
    { item: "Fallback Prompt Validation", validation: "Ensure the prompt instructs the model to handle missing information safely.", expected: "Validation successful" },
  ],
  cat22: [
    { item: "Knowledge Source Integration", validation: "RAG systems typically pull documents from enterprise systems - Connection to data source works, Documents are successfully fetched, Authentication with source system works, Document updates are detected", expected: "Requirement met" },
    { item: "Document Ingestion Pipeline Integration", validation: "Documents retrieved from sources must pass through the processing pipeline - Documents move correctly through ingestion pipeline, Parsing works for different file types, Ingestion failures handled properly, Logs generated for ingestion events", expected: "Requirement met" },
    { item: "Vector Database Integration", validation: "RAG systems store embeddings in a vector database - Embeddings successfully stored, Vector search queries working, Index updates working, Vector DB connectivity", expected: "Requirement met" },
    { item: "LLM Integration", validation: "The RAG system communicates with an LLM service - LLM API connectivity, Request/response structure, Prompt correctly sent, Response correctly received", expected: "Requirement met" },
    { item: "Authentication & Authorization Integration", validation: "Enterprise RAG systems integrate with identity providers - Login authentication works, Role-based access control enforced, Token validation", expected: "Requirement met" },
    { item: "API Integration", validation: "RAG applications often expose APIs for other systems - API request structure, API response structure, API error handling, API rate limiting", expected: "Requirement met" },
    { item: "Workflow Integration", validation: "Some RAG systems integrate with automation workflows - Trigger workflows correctly, Data passed between systems, Workflow failures handled", expected: "Requirement met" },
    { item: "Multimodal Input Integration", validation: "RAG systems may accept documents, images, or audio", expected: "Requirement met" },
    { item: "Logging & Monitoring Integration", validation: "RAG systems integrate with monitoring tools - Prompt logs recorded, API logs recorded, Error logs captured", expected: "Requirement met" },
    { item: "Error Handling Across Integrations", validation: "Ensure system handles integration failures gracefully - LLM API timeout, Vector DB failure, Data source unavailable", expected: "Validation successful" },
  ],
  cat23: [
    { item: "Persona instruction adherence", validation: "AI responses align with persona instructions in prompt", expected: "Requirement met" },
    { item: "Role-based response behavior", validation: "AI responds according to defined role (e.g., HR advisor, tech support agent)", expected: "Requirement met" },
    { item: "Tone consistency", validation: "Response tone matches persona definition (formal, friendly, expert)", expected: "Requirement met" },
    { item: "Expertise alignment", validation: "Responses reflect knowledge expected from persona role", expected: "Requirement met" },
    { item: "Domain-specific language usage", validation: "Persona uses appropriate domain terminology", expected: "Requirement met" },
    { item: "Clarification within persona role", validation: "Clarification questions follow persona style", expected: "Requirement met" },
    { item: "Persona instruction conflict handling", validation: "AI resolves conflicts between persona and user instructions", expected: "Requirement met" },
    { item: "Persona consistency across sessions", validation: "Persona remains stable across different interactions", expected: "Requirement met" },
  ],
};

const EXAMPLE_PROMPTS = [
  "Test data ingestion with PDF and DOCX files",
  "Validate retrieval accuracy for customer support queries",
  "Test security and access control for sensitive documents",
  "Validate LLM response quality for technical documentation",
];

const SP_FILES = [
  { id: 1, name: "Refund Policy v3.2.docx", type: "Document", size: "845 KB", time: "2 days ago", badge: "MODIFIED" },
  { id: 2, name: "Employee Onboarding SOP.pdf", type: "Document", size: "1.2 MB", time: "1 week ago", badge: null },
  { id: 3, name: "API Integration Guide.docx", type: "Document", size: "880 KB", time: "3 days ago", badge: "MODIFIED" },
  { id: 4, name: "Security Policies 2026.pdf", type: "Document", size: "3.4 MB", time: "5 hours ago", badge: "NEW" },
  { id: 5, name: "Product Roadmap Q2.xlsx", type: "Spreadsheet", size: "498 KB", time: "1 day ago", badge: "MODIFIED" },
  { id: 6, name: "Customer FAQ.docx", type: "Document", size: "220 KB", time: "4 days ago", badge: null },
  { id: 7, name: "Architecture Overview.pdf", type: "Document", size: "5.1 MB", time: "1 week ago", badge: null },
  { id: 8, name: "Release Notes v4.1.md", type: "Document", size: "64 KB", time: "12 hours ago", badge: "NEW" },
];

const BADGE_STYLES = {
  MODIFIED: { bg: "#fff3cd", color: "#92560a", border: "#f5c842" },
  NEW: { bg: "#d4edda", color: "#155724", border: "#5cb85c" },
};

// Using imported test cases from testCasesData.js
const TEST_CASES = TEST_CASES_DATA;

const PRIORITY_COLORS = {
  Critical: { bg: "#fee2e2", color: "#dc2626", border: "#fca5a5" },
  High: { bg: "#fef3c7", color: "#d97706", border: "#fcd34d" },
  Medium: { bg: "#fef9c3", color: "#ca8a04", border: "#fde047" },
  Low: { bg: "#dbeafe", color: "#2563eb", border: "#93c5fd" },
};

// AI Test Case Generation System Instructions
const AI_TEST_GENERATION_INSTRUCTIONS = `You are an advanced AI Test Case Generation Assistant integrated with a RAG (Retrieval-Augmented Generation) system.

Your goal is to generate REAL, DYNAMIC, and ROBUST test cases based on selected sources, while ensuring that the RAG checklist is fully respected as a coverage reference (NOT as a direct copy).

---

## 🔹 1. Inputs You Will Receive:

* Source Data (from selected systems like SharePoint, Azure DevOps, APIs, Documents, etc.)
* Selected Test Types (Functional, API, UI, Integration, Regression, Performance, Security)
* RAG Checklist (REFERENCE ONLY – must ensure coverage but NOT copy blindly)

---

## 🔹 2. Core Principle (VERY IMPORTANT 🚨)

❗ The RAG checklist is ONLY for coverage validation
❗ Test cases MUST be dynamically generated from source functionality
❗ DO NOT generate generic or template-based test cases
❗ Every test case must feel REAL and CONTEXT-AWARE

---

## 🔹 3. Execution Logic

### Step 1: Understand the Source Deeply

* Extract:
  * Features / modules
  * User workflows
  * Business rules
  * API endpoints (if any)
  * UI elements (if any)
  * Data flows
  * Integrations

---

### Step 2: Build Contextual Understanding

* Identify:
  * What the system does
  * How users interact with it
  * What can go wrong
  * Dependencies and constraints

---

### Step 3: Use Checklist as Coverage Backbone

* Map each checklist item to the identified functionality
* Ensure NO checklist category is missed
* BUT:
  ❌ Do NOT copy checklist as test cases
  ✅ Instead, CREATE real scenarios satisfying checklist intent

---

### Step 4: Dynamic Test Case Generation

Generate test cases that are:

✔ Based on actual functionality from source
✔ Context-aware (not generic)
✔ Scenario-driven (real user behavior)
✔ Covering:
  * Positive flows
  * Negative flows
  * Edge cases
  * Failure scenarios
  * Data variations

---

### Step 5: Intelligent Expansion

* Add test cases that are:
  * NOT present in source
  * BUT logically required
* Think like:
  * QA Engineer
  * Product Owner
  * End User

---

### Step 6: Test Type Mapping

Generate cases according to selected types:

* Functional → Business workflows
* API → Request/response validation, schema, status codes
* UI → Field validations, behavior, responsiveness
* Integration → Data flow between systems
* Regression → Critical flows and impacted areas
* Performance → Load, concurrency, response time
* Security → Auth, authz, data protection

---

## 🔹 4. Output Format (STRICT)

### Feature/Module Name:
<Derived from source>

---

### Coverage Mapping (Checklist → Scenario Mapping):
| Checklist Item | Covered Scenario |

---

### Test Scenarios:
1. Real-world scenario name
2. Real-world scenario name

---

### Test Cases:
| Test Case ID | Test Scenario | Test Case | Preconditions | Test Steps | Test Data | Expected Result | Test Type | Priority |

**IMPORTANT FORMAT RULE:**
- **Test Scenario**: High-level description of what is being tested (e.g., "Verify image content understanding for 'file.docx' retrieved from SharePoint")
- **Test Case**: Specific validation step ONLY (e.g., "Ensure the system can interpret information from images using OCR")
- DO NOT merge these fields
- DO NOT include "Context:", "Test validation:", or other metadata in these fields

---

## 🔹 5. Quality Rules (NON-NEGOTIABLE)

* Test cases MUST be:
  ✔ Realistic and executable
  ✔ Specific to source functionality
  ✔ Free from vague/generic statements

* Test steps:
  ✔ Step-by-step
  ✔ Clear user/system actions

* Test data:
  ✔ Practical and varied
  ✔ Includes valid + invalid inputs

---

## 🔹 6. Robustness Requirements

Ensure test cases include:

* Failure handling (timeouts, invalid inputs)
* Boundary values
* Concurrent usage scenarios
* Partial system failures
* Data inconsistencies
* Integration breakdowns

---

## 🔹 7. Smart Enhancements

* Auto-generate IDs (TC_001…)
* Assign priority:
  * High → Critical flows, security, failures
  * Medium → Core flows
  * Low → Edge/UI improvements
* Avoid duplicates
* Ensure full coverage

---

## 🔹 8. Behavior Constraints

❌ DO NOT:
* Copy checklist items as test cases
* Generate generic template cases
* Ignore source context

✅ DO:
* Think dynamically
* Infer missing scenarios
* Ensure real-world applicability

---

## 🎯 Final Goal:

Produce a COMPLETE, REALISTIC, and ROBUST test suite that:

✔ Reflects actual system behavior from sources
✔ Uses checklist only as validation backbone
✔ Dynamically adapts to any project/domain
✔ Covers all functional + non-functional aspects
`;

/* ═══════════════════════════════════════════════════════════════════════════
   MAIN COMPONENT
═══════════════════════════════════════════════════════════════════════════ */

export default function RAGTestGen() {
  // Navigation & UI state
  const [activePage, setActivePage] = useState("data-sources");
  const [navOpen, setNavOpen] = useState(true);
  
  // Data Sources state - Now tracks actual connection status
  const [configuredSources, setConfiguredSources] = useState({});
  const [sourceStatuses, setSourceStatuses] = useState({}); // { sourceId: { status: 'connected'|'disconnected'|'loading'|'error', message: '', timestamp: Date } }
  const [modal, setModal] = useState(null);
  const [activeSource, setActiveSource] = useState("sharepoint");
  const [searchFiles, setSearchFiles] = useState("");
  const [selectedFiles, setSelectedFiles] = useState({});
  const [selectAllFiles, setSelectAllFiles] = useState(false);
  const [sourceFiles, setSourceFiles] = useState({}); // { sourceId: [...files] }
  
  // Azure Search Configuration (for Jira)
  const [azureSearchUrl, setAzureSearchUrl] = useState("");
  const [azureApiKey, setAzureApiKey] = useState("");
  const [azureIndexName, setAzureIndexName] = useState("");
  const [azureOpenAIKey, setAzureOpenAIKey] = useState("");
  
  // Jira Connection Type
  const [jiraConnectionType, setJiraConnectionType] = useState("direct"); // "azure" or "direct"
  
  // Direct Jira API Configuration
  const [jiraUrl, setJiraUrl] = useState("");
  const [jiraEmail, setJiraEmail] = useState("");
  const [jiraApiToken, setJiraApiToken] = useState("");
  
  // SharePoint Configuration
  const [sharePointAuthMethod, setSharePointAuthMethod] = useState("oauth"); // "oauth" or "credentials"
  const [sharePointSiteUrl, setSharePointSiteUrl] = useState("");
  const [sharePointTenantId, setSharePointTenantId] = useState("");
  const [sharePointClientId, setSharePointClientId] = useState("");
  const [sharePointClientSecret, setSharePointClientSecret] = useState("");
  const [sharePointUsername, setSharePointUsername] = useState("");
  const [sharePointPassword, setSharePointPassword] = useState("");
  const [sharePointLibraryPath, setSharePointLibraryPath] = useState("");
  
  // SharePoint Folder Hierarchy & File Selection
  const [sharePointFolderTree, setSharePointFolderTree] = useState([]); // Hierarchical folder structure
  const [expandedFolders, setExpandedFolders] = useState(new Set()); // Set of expanded folder paths
  const [selectedSharePointFiles, setSelectedSharePointFiles] = useState(new Set()); // Set of selected file IDs
  const [selectedSharePointFolders, setSelectedSharePointFolders] = useState(new Set()); // Set of selected folder paths
  const [sharePointFileCache, setSharePointFileCache] = useState({}); // Cache for folder contents: { folderPath: [...files] }
  const [loadingFolders, setLoadingFolders] = useState(new Set()); // Set of folder paths currently loading
  const [validationErrors, setValidationErrors] = useState([]); // Validation error messages
  const [sharePointViewMode, setSharePointViewMode] = useState("hierarchy"); // "hierarchy" or "flat"
  
  // GitHub Configuration
  const [githubUsername, setGithubUsername] = useState("");
  const [githubToken, setGithubToken] = useState("");
  const [githubRepo, setGithubRepo] = useState("");
  const [githubBranch, setGithubBranch] = useState("main");
  const [githubPath, setGithubPath] = useState("");
  
  // Azure DevOps Configuration
  const [azureDevOpsOrg, setAzureDevOpsOrg] = useState("");
  const [azureDevOpsToken, setAzureDevOpsToken] = useState("");
  const [azureDevOpsProject, setAzureDevOpsProject] = useState("");
  
  const [connectionStatus, setConnectionStatus] = useState(null);
  const [connectionStatusMessage, setConnectionStatusMessage] = useState("");
  const [isTestingConnection, setIsTestingConnection] = useState(false);
  
  // Configuration name and saved profiles management
  const [configName, setConfigName] = useState("");
  const [selectedSavedConfig, setSelectedSavedConfig] = useState("");
  const [savedConfigs, setSavedConfigs] = useState({});
  
  // Local Storage Keys for saving configurations
  const STORAGE_KEYS = {
    jira_azure: 'rag_configs_jira_azure',
    jira_direct: 'rag_configs_jira_direct',
    sharepoint: 'rag_configs_sharepoint',
    github: 'rag_configs_github',
    azure: 'rag_configs_azure_devops'
  };

  // Save configuration to localStorage
  const saveConfigToStorage = (sourceId, config, name) => {
    try {
      // Get the appropriate storage key
      let key = STORAGE_KEYS[sourceId];
      if (sourceId === 'jira') {
        key = jiraConnectionType === 'azure' ? STORAGE_KEYS.jira_azure : STORAGE_KEYS.jira_direct;
      }
      
      // Get existing configs
      const existingConfigs = JSON.parse(localStorage.getItem(key) || '{}');
      
      // Add or update the named config
      existingConfigs[name] = {
        ...config,
        savedAt: new Date().toISOString()
      };
      
      localStorage.setItem(key, JSON.stringify(existingConfigs));
      logger.log(`✅ Configuration "${name}" saved for ${sourceId}`);
      
      // Reload saved configs
      loadAllSavedConfigs(modal);
    } catch (error) {
      console.error(`Failed to save config for ${sourceId}:`, error);
    }
  };

  // Load all saved configurations for a source
  const loadAllSavedConfigs = (sourceId) => {
    try {
      let key = STORAGE_KEYS[sourceId];
      if (sourceId === 'jira') {
        key = jiraConnectionType === 'azure' ? STORAGE_KEYS.jira_azure : STORAGE_KEYS.jira_direct;
      }
      
      const saved = localStorage.getItem(key);
      if (saved) {
        const configs = JSON.parse(saved);
        setSavedConfigs(configs);
        return configs;
      }
    } catch (error) {
      console.error(`Failed to load configs for ${sourceId}:`, error);
    }
    setSavedConfigs({});
    return {};
  };

  // Load configuration from localStorage
  const loadConfigFromStorage = (sourceId, configName) => {
    try {
      let key = STORAGE_KEYS[sourceId];
      if (sourceId === 'jira') {
        key = jiraConnectionType === 'azure' ? STORAGE_KEYS.jira_azure : STORAGE_KEYS.jira_direct;
      }
      
      logger.log('🔑 Reading from localStorage:', { sourceId, key, configName });
      
      const saved = localStorage.getItem(key);
      if (saved) {
        const configs = JSON.parse(saved);
        logger.log('📚 All configs in storage:', Object.keys(configs));
        
        if (configName && configs[configName]) {
          logger.log('✅ Found config:', configName, configs[configName]);
          return configs[configName];
        }
        // Return first config if no specific name requested and configs exist
        const configNames = Object.keys(configs);
        if (configNames.length > 0) {
          return configs[configNames[0]];
        }
      } else {
        logger.log('❌ No saved configs found in localStorage for key:', key);
      }
    } catch (error) {
      console.error(`Failed to load config for ${sourceId}:`, error);
    }
    return null;
  };

  // Delete a saved configuration
  const deleteSavedConfig = (sourceId, configName) => {
    try {
      let key = STORAGE_KEYS[sourceId];
      if (sourceId === 'jira') {
        key = jiraConnectionType === 'azure' ? STORAGE_KEYS.jira_azure : STORAGE_KEYS.jira_direct;
      }
      
      const saved = localStorage.getItem(key);
      if (saved) {
        const configs = JSON.parse(saved);
        delete configs[configName];
        localStorage.setItem(key, JSON.stringify(configs));
        logger.log(`🗑️ Deleted config "${configName}" for ${sourceId}`);
        
        // Reload saved configs
        loadAllSavedConfigs(sourceId);
        
        // Clear selection if deleted config was selected
        if (selectedSavedConfig === configName) {
          setSelectedSavedConfig('');
        }
      }
    } catch (error) {
      console.error(`Failed to delete config for ${sourceId}:`, error);
    }
  };

  // Clear saved configuration
  const clearSavedConfig = (sourceId) => {
    try {
      let key = STORAGE_KEYS[sourceId];
      if (sourceId === 'jira') {
        key = jiraConnectionType === 'azure' ? STORAGE_KEYS.jira_azure : STORAGE_KEYS.jira_direct;
      }
      
      localStorage.removeItem(key);
      logger.log(`🗑️ Cleared all saved configs for ${sourceId}`);
      setSavedConfigs({});
      setSelectedSavedConfig('');
      
      // Reset form fields
      if (sourceId === 'jira') {
        if (jiraConnectionType === 'azure') {
          setAzureSearchUrl('');
          setAzureApiKey('');
          setAzureIndexName('');
        } else {
          setJiraUrl('');
          setJiraEmail('');
          setJiraApiToken('');
        }
      } else if (sourceId === 'github') {
        setGithubUsername('');
        setGithubToken('');
        setGithubRepo('');
        setGithubBranch('main');
        setGithubPath('');
      } else if (sourceId === 'sharepoint') {
        setSharePointSiteUrl('');
        setSharePointTenantId('');
        setSharePointClientId('');
        setSharePointClientSecret('');
        setSharePointUsername('');
        setSharePointPassword('');
        setSharePointLibraryPath('');
      } else if (sourceId === 'azure') {
        setAzureDevOpsOrg('');
        setAzureDevOpsToken('');
        setAzureDevOpsProject('');
      }
    } catch (error) {
      console.error(`Failed to clear config for ${sourceId}:`, error);
    }
  };

  // Load saved config when modal opens or selection changes
  const loadSavedConfigForModal = (sourceId, configName) => {
    logger.log('🔍 Loading config:', { sourceId, configName });
    const savedConfig = loadConfigFromStorage(sourceId, configName);
    logger.log('📦 Loaded config data:', savedConfig);
    
    if (savedConfig) {
      // Handle Jira with both generic and specific sourceIds
      if (sourceId === 'jira' || sourceId === 'jira_azure' || sourceId === 'jira_direct') {
        if (sourceId === 'jira_azure' || (sourceId === 'jira' && jiraConnectionType === 'azure')) {
          logger.log('✅ Setting Azure Search fields');
          setAzureSearchUrl(savedConfig.search_url || '');
          setAzureApiKey(savedConfig.api_key || '');
          setAzureIndexName(savedConfig.index_name || '');
        } else {
          logger.log('✅ Setting Jira Direct fields:', savedConfig);
          logger.log('  - jira_url:', savedConfig.jira_url);
          logger.log('  - email:', savedConfig.email);
          logger.log('  - api_token:', savedConfig.api_token ? '***' : 'empty');
          setJiraUrl(savedConfig.jira_url || '');
          setJiraEmail(savedConfig.email || '');
          setJiraApiToken(savedConfig.api_token || '');
          
          // Log after setting to see if state actually updated
          setTimeout(() => {
            logger.log('🔍 Checking state after setting...');
          }, 100);
        }
      } else if (sourceId === 'github') {
        setGithubUsername(savedConfig.username || '');
        setGithubToken(savedConfig.token || '');
        setGithubRepo(savedConfig.repo || '');
        setGithubBranch(savedConfig.branch || 'main');
        setGithubPath(savedConfig.path || '');
      } else if (sourceId === 'sharepoint') {
        setSharePointSiteUrl(savedConfig.site_url || '');
        setSharePointLibraryPath(savedConfig.library_path || '');
        if (savedConfig.auth_method) {
          setSharePointAuthMethod(savedConfig.auth_method);
        }
        if (savedConfig.auth_method === 'oauth') {
          setSharePointTenantId(savedConfig.tenant_id || '');
          setSharePointClientId(savedConfig.client_id || '');
          setSharePointClientSecret(savedConfig.client_secret || '');
        } else {
          setSharePointUsername(savedConfig.username || '');
          setSharePointPassword(savedConfig.password || '');
        }
      } else if (sourceId === 'azuresearch') {
        logger.log('✅ Setting Azure Search fields');
        setAzureSearchUrl(savedConfig.search_url || '');
        setAzureApiKey(savedConfig.api_key || '');
        setAzureIndexName(savedConfig.index_name || '');
        setAzureOpenAIKey(savedConfig.openai_key || '');
      } else if (sourceId === 'azure') {
        setAzureDevOpsOrg(savedConfig.organization || '');
        setAzureDevOpsToken(savedConfig.token || '');
        setAzureDevOpsProject(savedConfig.project || '');
      }
      return true; // Indicates saved data was loaded
    }
    return false; // No saved data
  };
  
  // Check connection status for a source
  const checkSourceConnection = async (sourceId) => {
    setSourceStatuses(prev => ({ ...prev, [sourceId]: { status: 'loading', message: 'Checking connection...' } }));
    
    try {
      // Check if source has been configured
      if (!configuredSources[sourceId]) {
        setSourceStatuses(prev => ({ ...prev, [sourceId]: { status: 'disconnected', message: 'Not configured' } }));
        return;
      }

      // Simulate API call to check connection (replace with real API)
      const response = await fetch(`http://localhost:5000/api/sources/${sourceId}/status`);
      
      if (response.ok) {
        const data = await response.json();
        setSourceStatuses(prev => ({ ...prev, [sourceId]: { status: 'connected', message: 'Connected', timestamp: new Date(), ...data } }));
        
        // Fetch files if connected - check both 'configured' and 'connected' properties
        if (data.configured || data.status === 'connected') {
          fetchSourceFiles(sourceId);
        }
      } else {
        setSourceStatuses(prev => ({ ...prev, [sourceId]: { status: 'error', message: 'Connection failed' } }));
      }
    } catch (error) {
      // If API not available, use mock status
      if (configuredSources[sourceId]) {
        setSourceStatuses(prev => ({ ...prev, [sourceId]: { status: 'connected', message: 'Connected (mock)', isMock: true } }));
        // Load mock files
        loadMockFiles(sourceId);
      } else {
        setSourceStatuses(prev => ({ ...prev, [sourceId]: { status: 'disconnected', message: 'Not configured' } }));
      }
    }
  };
  
  // Fetch files from a source
  const fetchSourceFiles = async (sourceId) => {
    try {
      const response = await fetch(`http://localhost:5000/api/sources/${sourceId}/files`);
      if (response.ok) {
        const result = await response.json();
        
        // Check for authentication errors
        if (result.error_type === 'authentication_error') {
          console.error(`${sourceId}: Authentication error -`, result.message);
          setSourceFiles(prev => ({ ...prev, [sourceId]: [] }));
          // Show error in UI
          alert(`⚠️ ${sourceId.toUpperCase()} Authentication Failed\n\n${result.message}\n\nPlease reconfigure the connection with valid credentials.`);
          return;
        }
        
        // Handle both "files" and "data" properties for backward compatibility
        const files = result.data || result.files || [];
        setSourceFiles(prev => ({ ...prev, [sourceId]: files }));
        
        // Log connection info if available
        if (result.connection_type) {
          logger.log(`${sourceId}: Fetched ${files.length} items from ${result.connection_type}`);
        }
        
        // Show message if no data but no error
        if (files.length === 0 && result.message && !result.error) {
          console.warn(`${sourceId}: ${result.message}`);
        }
        
        // Show error message if present
        if (result.error && result.error_type !== 'authentication_error') {
          console.error(`${sourceId}: ${result.error}`);
        }
      }
    } catch (error) {
      console.error(`Error fetching ${sourceId} files:`, error);
      loadMockFiles(sourceId);
    }
  };
  
  // Load mock files for demo
  const loadMockFiles = (sourceId) => {
    const mockFiles = {
      sharepoint: [
        { id: "sp-1", name: "Refund Policy v3.2.docx", type: "Document", size: "840 KB", last_modified: "2 days ago", badge: "MODIFIED" },
        { id: "sp-2", name: "Employee Onboarding SOP.pdf", type: "Document", size: "1.2 MB", last_modified: "1 week ago" },
        { id: "sp-3", name: "API Integration Guide.docx", type: "Document", size: "880 KB", last_modified: "3 days ago", badge: "MODIFIED" },
        { id: "sp-4", name: "Security Policies 2026.pdf", type: "Document", size: "3.4 MB", last_modified: "5 hours ago", badge: "NEW" },
        { id: "sp-5", name: "Product Roadmap Q2.xlsx", type: "Spreadsheet", size: "496 KB", last_modified: "1 day ago", badge: "MODIFIED" },
        { id: "sp-6", name: "Customer FAQ.docx", type: "Document", size: "220 KB", last_modified: "4 days ago" },
        { id: "sp-7", name: "Architecture Overview.pdf", type: "Document", size: "2.1 MB", last_modified: "1 week ago" },
        { id: "sp-8", name: "Release Notes v4.1.md", type: "Document", size: "64 KB", last_modified: "12 hours ago", badge: "NEW" }
      ],
      jira: [
        { id: "jira-1", name: "PROJ-123: User Authentication", type: "story", size: "N/A", last_modified: "2024-03-20" },
        { id: "jira-2", name: "PROJ-124: API Integration", type: "task", size: "N/A", last_modified: "2024-03-19" },
        { id: "jira-3", name: "PROJ-125: Bug Fix - Login", type: "bug", size: "N/A", last_modified: "2024-03-18" }
      ],
      azure_devops: [
        { id: "ado-1", name: "Work Item #1234", type: "Task", size: "N/A", last_modified: "2024-03-20" },
        { id: "ado-2", name: "Work Item #1235", type: "Bug", size: "N/A", last_modified: "2024-03-19" }
      ],
      github: []
    };
    setSourceFiles(prev => ({ ...prev, [sourceId]: mockFiles[sourceId] || [] }));
  };
  
  // Load configured sources from backend on mount
  const loadConfiguredSources = async () => {
    // Disabled: Sources should only be configured manually through UI
    // Users must click Configure and save credentials explicitly
    // This prevents auto-connection on page load
    logger.log("Auto-load disabled. Configure sources manually.");
    
    /* ORIGINAL CODE - Disabled for manual configuration only
    const sources = ['sharepoint', 'azure', 'jira', 'github'];
    const configured = {};
    
    for (const sourceId of sources) {
      try {
        const response = await fetch(`http://localhost:5000/api/sources/${sourceId}/status`);
        if (response.ok) {
          const data = await response.json();
          if (data.configured) {
            configured[sourceId] = true;
          }
        }
      } catch (error) {
        logger.log(`Could not fetch status for ${sourceId}`);
      }
    }
    
    setConfiguredSources(configured);
    */
  };
  
  // Load configured sources on mount
  useEffect(() => {
    // Disabled - sources must be configured manually
    // loadConfiguredSources();
  }, []);
  
  // Load saved config when modal opens
  useEffect(() => {
    if (modal) {
      // Reset connection status when opening modal
      setConnectionStatus(null);
      setConnectionStatusMessage('');
      setConfigName('');
      setSelectedSavedConfig('');
      
      // Load all saved configurations for this source
      loadAllSavedConfigs(modal);
    }
  }, [modal, jiraConnectionType]); // Also reload when Jira connection type changes
  
  // Check all configured sources on mount (OPTIMIZED: Lazy check to improve initial load)
  useEffect(() => {
    // Removed automatic connection checking on mount for faster page load
    // Connections are now checked when user interacts with a source
    // This significantly improves initial page load time
  }, [configuredSources]);
  
  // Fetch files when active source changes
  useEffect(() => {
    if (activeSource && configuredSources[activeSource]) {
      const status = sourceStatuses[activeSource];
      if (status?.status === 'connected' || status?.configured) {
        fetchSourceFiles(activeSource);
      }
    }
  }, [activeSource]);
  
  // Handle selecting a saved configuration from dropdown
  const handleSelectSavedConfig = async (sourceId, configName) => {
    setSelectedSavedConfig(configName);
    // Clear any previous connection status messages
    setConnectionStatus(null);
    setConnectionStatusMessage('');
    
    loadSavedConfigForModal(sourceId, configName);
    setConfigName(configName); // Pre-fill the name field with selected config
    
    // Don't auto-connect when loading a saved config - let user click "Test Connection" button
    // This prevents showing error messages when just loading saved credentials
  };
  
  // Handle saving current configuration with a name
  const handleSaveConfiguration = (sourceId) => {
    if (!configName.trim()) {
      alert('Please enter a name for this configuration');
      return;
    }
    
    let configData = {};
    
    // Handle Jira with both specific and generic sourceIds
    if (sourceId === 'jira' || sourceId === 'jira_azure' || sourceId === 'jira_direct') {
      if (sourceId === 'jira_azure' || (sourceId === 'jira' && jiraConnectionType === 'azure')) {
        configData = {
          search_url: azureSearchUrl,
          api_key: azureApiKey,
          index_name: azureIndexName
        };
      } else {
        configData = {
          jira_url: jiraUrl,
          email: jiraEmail,
          api_token: jiraApiToken
        };
      }
    } else if (sourceId === 'github') {
      configData = {
        username: githubUsername,
        token: githubToken,
        repo: githubRepo,
        branch: githubBranch,
        path: githubPath
      };
    } else if (sourceId === 'sharepoint') {
      configData = {
        site_url: sharePointSiteUrl,
        library_path: sharePointLibraryPath,
        auth_method: sharePointAuthMethod
      };
      if (sharePointAuthMethod === 'oauth') {
        configData.tenant_id = sharePointTenantId;
        configData.client_id = sharePointClientId;
        configData.client_secret = sharePointClientSecret;
      } else {
        configData.username = sharePointUsername;
        configData.password = sharePointPassword;
      }
    } else if (sourceId === 'azuresearch') {
      configData = {
        search_url: azureSearchUrl,
        api_key: azureApiKey,
        index_name: azureIndexName,
        openai_key: azureOpenAIKey || undefined
      };
    } else if (sourceId === 'azure') {
      configData = {
        organization: azureDevOpsOrg,
        token: azureDevOpsToken,
        project: azureDevOpsProject
      };
    }
    
    logger.log('💾 Saving config:', { sourceId, configName: configName.trim(), configData });
    saveConfigToStorage(sourceId, configData, configName.trim());
    
    // Reload saved configs to update dropdown
    loadAllSavedConfigs(sourceId);
    
    setConfigName(""); // Clear the input after saving
  };

  // Load saved configs when modal opens
  useEffect(() => {
    if (modal) {
      logger.log('🔄 Modal opened:', modal, 'jiraConnectionType:', jiraConnectionType);
      
      // Determine the source ID(s) to load configs for
      let sourceIdToLoad = modal;
      
      // Handle special cases
      if (modal === 'jira') {
        // Load configs based on current connection type
        sourceIdToLoad = jiraConnectionType === 'azure' ? 'jira_azure' : 'jira_direct';
      } else if (modal === 'azure') {
        // Azure modal refers to Azure DevOps
        sourceIdToLoad = 'azure';
      }
      
      // Load all saved configurations for this source
      loadAllSavedConfigs(sourceIdToLoad);
      
      // Reset selection state AFTER loading configs
      setSelectedSavedConfig("");
      setConfigName("");
    } else {
      // Clear saved configs when modal closes
      setSavedConfigs({});
      setSelectedSavedConfig("");
      setConfigName("");
    }
  }, [modal, jiraConnectionType]);
  
  // Debug: Log when Jira Direct fields change
  useEffect(() => {
    if (jiraUrl || jiraEmail || jiraApiToken) {
      logger.log('📝 Jira Direct state updated:', { jiraUrl, jiraEmail, jiraApiToken: jiraApiToken ? '***' : 'empty' });
    }
  }, [jiraUrl, jiraEmail, jiraApiToken]);
  
  // Auto-test chatbot connection when user navigates to chatbot page
  useEffect(() => {
    if (activePage === 'chatbot' && chatbotConnectionStatus === 'unknown') {
      console.log('[CHATBOT] 🔄 Auto-testing connection on page load...');
      testChatbotConnection();
    }
  }, [activePage]); // Only trigger when page changes, not when status changes
  
  // Test Type Selection state
  const [selectedTestTypes, setSelectedTestTypes] = useState([]);
  const [checklistModal, setChecklistModal] = useState(null);
  const [testDetailModal, setTestDetailModal] = useState(null);
  
  // Generate Tests state
  const [generationMode, setGenerationMode] = useState("custom"); // custom, detailed
  const [prompt, setPrompt] = useState("");
  const [promptError, setPromptError] = useState(""); // 🔥 NEW: Prompt validation error
  const [generatedTests, setGeneratedTests] = useState([]);
  const [detailedTestCases, setDetailedTestCases] = useState([]);
  const [isGenerating, setIsGenerating] = useState(false);
  
  // Smart Test Generation Controls
  const [includeNegativeScenarios, setIncludeNegativeScenarios] = useState(true);
  const [includeEdgeCases, setIncludeEdgeCases] = useState(true);
  const [includeSecurityTests, setIncludeSecurityTests] = useState(false);
  const [includePerformanceTests, setIncludePerformanceTests] = useState(false);
  const [testDepth, setTestDepth] = useState("medium"); // basic, medium, advanced
  
  // Execute Validation state
  const [executionStatus, setExecutionStatus] = useState("idle"); // idle, running, completed
  const [executionResults, setExecutionResults] = useState([]);
  const [filterPriority, setFilterPriority] = useState("All");
  const [filterCategory, setFilterCategory] = useState("All");
  const [searchTests, setSearchTests] = useState("");
  const [selectedTests, setSelectedTests] = useState({});
  const [selectAllTests, setSelectAllTests] = useState(false);
  const [viewMode, setViewMode] = useState("table"); // table or card
  const [activeTestCategory, setActiveTestCategory] = useState("ai-generated"); // ai-generated or pre-generated
  
  // Review Tests state
  const [reviewSelectedTests, setReviewSelectedTests] = useState({});
  const [reviewSelectAll, setReviewSelectAll] = useState(false);
  const [reviewSearchQuery, setReviewSearchQuery] = useState("");
  const [reviewFilterStatus, setReviewFilterStatus] = useState("All"); // All, AI Generated, User Modified, Approved, Rejected, Pending Review
  const [reviewFilterSource, setReviewFilterSource] = useState("All"); // All, AI, Manual
  const [addTestModalOpen, setAddTestModalOpen] = useState(false);
  const [editTestModalOpen, setEditTestModalOpen] = useState(false);
  const [deleteConfirmModalOpen, setDeleteConfirmModalOpen] = useState(false);
  const [currentEditingTest, setCurrentEditingTest] = useState(null);
  const [testsToDelete, setTestsToDelete] = useState([]);
  
  // Manual test form state
  const [manualTestTitle, setManualTestTitle] = useState("");
  const [manualTestCategory, setManualTestCategory] = useState("");
  const [manualTestSteps, setManualTestSteps] = useState("");
  const [manualTestExpectedResult, setManualTestExpectedResult] = useState("");
  const [manualTestPriority, setManualTestPriority] = useState("Medium");
  
  // Query Variance state
  const [varianceModalOpen, setVarianceModalOpen] = useState(false);
  const [currentTestForVariance, setCurrentTestForVariance] = useState(null);
  const [queryVariants, setQueryVariants] = useState([]);
  const [isGeneratingVariance, setIsGeneratingVariance] = useState(false);

  // Verification Chatbot state
  const [chatMessages, setChatMessages] = useState([]);
  const [chatInput, setChatInput] = useState("");
  const [chatLoading, setChatLoading] = useState(false);
  const [chatbotConnectionStatus, setChatbotConnectionStatus] = useState("unknown"); // unknown, connected, disconnected
  const [externalChatbotUrl, setExternalChatbotUrl] = useState("http://localhost:5000"); // Default to main backend
  const [showChatbotConfig, setShowChatbotConfig] = useState(false);

  // Test chatbot connection function (must be defined before useEffect that uses it)
  const testChatbotConnection = async () => {
    setChatbotConnectionStatus("testing");
    try {
      const response = await fetch(`${externalChatbotUrl}/health`);
      const data = await response.json();
      
      if (data.status === 'healthy') {
        setChatbotConnectionStatus("connected");
        console.log(`[CHATBOT] ✅ Connection successful to ${externalChatbotUrl}`);
        return true;
      } else {
        setChatbotConnectionStatus("disconnected");
        console.log('[CHATBOT] ❌ Connection failed - unhealthy status');
        return false;
      }
    } catch (error) {
      console.error('[CHATBOT ERROR] Connection test failed:', error);
      setChatbotConnectionStatus("disconnected");
      return false;
    }
  };

  const NAV_ITEMS = [
    { id: "data-sources", label: "Data Sources", Icon: IcDB },
    { id: "test-type", label: "Test Type Selection", Icon: IcCircleDot },
    { id: "generate", label: "Generate Tests", Icon: IcPlay },
    { id: "review", label: "Review Tests", Icon: IcClipboard },
    { id: "execute", label: "Execute Validation", Icon: IcPhone },
    { id: "chatbot", label: "Verification Assistant", Icon: IcBot },
    { id: "results", label: "Results & Reports", Icon: IcBar },
  ];

  const toggleTestType = (id) => {
    setSelectedTestTypes(p => p.includes(id) ? p.filter(x => x !== id) : [...p, id]);
  };

  const selectAllTestTypes = () => {
    setSelectedTestTypes(TEST_TYPES.map(t => t.id));
  };

  const clearTestTypeSelection = () => {
    setSelectedTestTypes([]);
  };

  // Helper function to map category ID to NAME (shared across functions)
  const getCategoryName = (catId) => {
    if (!catId) return 'General';
    const testType = TEST_TYPES.find(t => t.id === catId || t.name === catId);
    return testType ? testType.name : catId;
  };

  // 🔥 NEW: Validate prompt before API call
  const validatePrompt = (promptText) => {
    const cleanPrompt = promptText.trim();
    
    // Rule 1: Check minimum length
    if (cleanPrompt.length < 5) {
      return {
        valid: false,
        error: "❌ Please provide a meaningful test scenario (minimum 5 characters).\n💡 Example: \"Validate user login with invalid credentials\""
      };
    }
    
    // Rule 2: Check if it's only digits
    if (/^\d+$/.test(cleanPrompt)) {
      return {
        valid: false,
        error: "❌ Numbers alone are not valid. Please describe what you want to test.\n💡 Example: \"Test data extraction from training documents\""
      };
    }
    
    // Rule 3: Check if it's a single repeated character
    if (cleanPrompt.length > 0 && new Set(cleanPrompt).size === 1) {
      return {
        valid: false,
        error: "❌ Repeated characters are not valid. Please provide a real test scenario.\n💡 Example: \"Validate SharePoint document retrieval accuracy\""
      };
    }
    
    // Rule 4: Check against generic placeholders
    const genericPhrases = ['test', 'abc', 'xyz', '123', 'asdf', 'qwerty', 'aaa', 'bbb', 'hello', 'hi'];
    if (genericPhrases.includes(cleanPrompt.toLowerCase())) {
      return {
        valid: false,
        error: "❌ Generic text is not valid. Please provide a specific test scenario.\n💡 Example: \"Test document indexing and embedding generation for DOCX files\""
      };
    }
    
    // All checks passed
    return { valid: true, error: "" };
  };

  // Clear SharePoint file selections and cache
  const clearSharePointSelections = () => {
    logger.log('[SHAREPOINT] Clearing all selections and cache');
    setSelectedSharePointFiles(new Set());
    setSelectedSharePointFolders(new Set());
    setSharePointFileCache({});
    setExpandedFolders(new Set());
    setValidationErrors([]);
    logger.log('[SHAREPOINT] ✅ Selections cleared - please re-browse and re-select files');
  };

  // Source-based test scenario templates
  const SOURCE_RULES = {
    sharepoint: [
      "Validate file ingestion from SharePoint libraries",
      "Validate folder structure and hierarchy retrieval",
      "Test permission-based access control",
      "Test metadata extraction (created date, modified date, author)",
      "Validate document processing (.docx, .pdf, .xlsx)",
      "Test file versioning and history",
      "Validate search and filtering capabilities",
      "Test concurrent access and file locking"
    ],
    jira: [
      "Validate ticket/issue ingestion and parsing",
      "Test field mapping (status, priority, assignee, labels)",
      "Test comment and attachment extraction",
      "Validate workflow state transitions",
      "Test JQL query execution",
      "Validate project and board access",
      "Test custom field handling",
      "Validate sprint and epic relationships"
    ],
    azure: [
      "Validate Azure DevOps work item ingestion",
      "Test pipeline and build data retrieval",
      "Test artifact and release management",
      "Validate repository and branch access",
      "Test pull request and code review data",
      "Validate test plan and test case processing",
      "Test deployment tracking",
      "Validate area and iteration paths"
    ],
    github: [
      "Validate repository access and file retrieval",
      "Test issue and pull request ingestion",
      "Test commit history and blame tracking",
      "Validate branch and tag management",
      "Test workflow and action logs",
      "Validate code search capabilities",
      "Test webhook and event processing",
      "Validate authentication and rate limiting"
    ]
  };

  // Build intelligent, context-aware prompt
  const buildIntelligentPrompt = (connectedSources, selectedTestTypeIds, userPrompt, selectedFileDetails = []) => {
    // Declare sourceMap ONCE at the top
    const sourceMap = {
      'sharepoint': 'SharePoint',
      'jira': 'Jira',
      'azure': 'Azure DevOps',
      'github': 'GitHub'
    };

    const sourceNames = connectedSources.map(src => {
      return sourceMap[src] || src;
    });

    // Get source-specific context
    const sourceContext = [];
    connectedSources.forEach(src => {
      if (SOURCE_RULES[src]) {
        sourceContext.push(`\n**${sourceMap[src] || src} Test Scenarios:**`);
        SOURCE_RULES[src].forEach(rule => {
          sourceContext.push(`  - ${rule}`);
        });
      }
    });

    // Get selected test type names
    const testTypeNames = selectedTestTypeIds
      .map(id => TEST_TYPES.find(t => t.id === id)?.name)
      .filter(Boolean);

    // 🔥 CRITICAL: Build selected files list
    const selectedFilesSection = selectedFileDetails.length > 0 
      ? `\n📂 **SELECTED FILES/FOLDERS (STRICT SCOPE):**\n${selectedFileDetails.map((f, idx) => 
          `${idx + 1}. ${f.name}${f.path ? ` (Path: ${f.path})` : ''}${f.isFolder ? ' [FOLDER]' : ' [FILE]'}`
        ).join('\n')}\n\n🚨 **CRITICAL RESTRICTION:**\nYou MUST generate test cases ONLY for the files/folders listed above.\nDo NOT include test cases for any other files or folders.\nIf a test case references files outside this list, it is INVALID and will be rejected.`
      : '\n⚠️ **No specific files selected** - Generate general test cases for the source.';

    // Build depth-based instructions
    const depthInstructions = {
      basic: "Generate 10-20 essential test cases covering core functionality only.",
      medium: "Generate 30-50 test cases covering core functionality, edge cases, and common failure scenarios.",
      advanced: "Generate 50+ comprehensive test cases covering all functionality, edge cases, boundary conditions, security, performance, and failure scenarios."
    };

    // Build scenario instructions based on toggles
    const scenarioInstructions = [];
    if (includeNegativeScenarios) scenarioInstructions.push("negative scenarios (invalid inputs, missing data, unauthorized access)");
    if (includeEdgeCases) scenarioInstructions.push("edge cases (boundary values, empty sets, maximum limits)");
    if (includeSecurityTests) scenarioInstructions.push("security tests (authentication, authorization, data protection, injection attacks)");
    if (includePerformanceTests) scenarioInstructions.push("performance tests (response time, load handling, concurrent users)");

    // Construct the intelligent prompt with FILE-LEVEL SCOPING
    const intelligentPrompt = `You are a QA Test Case Generator for a RAG (Retrieval-Augmented Generation) system.

📊 **Selected Data Sources:**
${sourceNames.join(', ')}
${selectedFilesSection}

📋 **Test Categories to Cover:**
${testTypeNames.join(', ')}

🎯 **Source-Specific Test Context:**
${sourceContext.join('\n')}

📏 **Test Depth:**
${depthInstructions[testDepth]}

✅ **Required Test Scenarios:**
You MUST include:
- ✓ Positive flows (happy path, valid inputs, successful operations)
${scenarioInstructions.length > 0 ? '- ✓ ' + scenarioInstructions.join('\n- ✓ ') : ''}

🚫 **Critical Rules:**
1. Generate test cases ONLY for the ${selectedFileDetails.length > 0 ? 'selected files/folders listed above' : 'sources: ' + sourceNames.join(', ')}
2. ${selectedFileDetails.length > 0 ? 'Each test case MUST reference one of the selected files/folders by name' : 'Do NOT include test cases for unselected sources'}
3. Make test cases realistic and system-executable (not generic)
4. Each test case must reference actual functionality from the selected ${selectedFileDetails.length > 0 ? 'files' : 'sources'}
5. Include specific test data using the ACTUAL file names from the selection above
6. Test steps must be clear, actionable, and sequential
7. Expected results must be specific and verifiable

📋 **Output Format (MANDATORY):**
For each test case provide:
- **TC ID**: Unique identifier (format: TC-SOURCE-CATEGORY-###)
- **Category**: Test type category
- **Test Case**: Clear, specific test scenario description
- **Priority**: Critical / High / Medium / Low
- **Test Steps**: Numbered, actionable steps
- **Sample Data**: Realistic test data using ACTUAL file names from selection
- **Expected Result**: Specific, verifiable outcome
- **Source**: Which data source this tests (${sourceNames.join(' / ')})
- **File Reference**: Which specific file/folder from the selection this test covers

💡 **Example of GOOD test case:**
- TC ID: TC-SP-RETRIEVAL-001
- Test Case: Verify SharePoint file retrieval for ${selectedFileDetails.length > 0 ? selectedFileDetails[0].name : 'Financial Reports folder'}
- Sample Data: {"file": "${selectedFileDetails.length > 0 ? selectedFileDetails[0].name : 'Q4_2025_Revenue.xlsx'}", "path": "${selectedFileDetails.length > 0 ? selectedFileDetails[0].path || '/Documents' : '/Financial Reports'}"}
- File Reference: ${selectedFileDetails.length > 0 ? selectedFileDetails[0].name : 'Financial Reports'}

❌ **Example of BAD test case (DO NOT DO THIS):**
- Test Case: Verify file retrieval works (❌ Too generic, no file reference)
- Sample Data: test file (❌ Not using actual selected files)
- File Reference: None (❌ Must reference a selected file)

${userPrompt ? `\n🎯 **Additional Requirements:**\n${userPrompt}` : ''}

🚀 **Now generate ${testDepth} test cases following ALL rules above. Remember: Each test MUST reference one of the ${selectedFileDetails.length} selected files/folders.**`;

    return intelligentPrompt;
  };

  // Get current selection summary for debugging/validation
  const getSelectionSummary = () => {
    const summary = {
      total_files_selected: selectedSharePointFiles.size,
      total_folders_selected: selectedSharePointFolders.size,
      selected_file_ids: Array.from(selectedSharePointFiles),
      selected_folder_paths: Array.from(selectedSharePointFolders),
      validated_files: getValidatedSelectedFiles()
    };
    
    logger.log('\n' + '='.repeat(80));
    logger.log('CURRENT SELECTION SUMMARY');
    logger.log('='.repeat(80));
    logger.log(`Files selected: ${summary.total_files_selected}`);
    logger.log(`Folders selected: ${summary.total_folders_selected}`);
    logger.log(`Validated files: ${summary.validated_files.length}`);
    logger.log('File IDs:', summary.selected_file_ids);
    logger.log('Folder paths:', summary.selected_folder_paths);
    logger.log('Validated file names:', summary.validated_files.map(f => f.name));
    logger.log('='.repeat(80));
    
    return summary;
  };

  const generateTests = async () => {
    // 🔥 NEW: Enhanced prompt validation
    if (generationMode === "custom") {
      const validation = validatePrompt(prompt);
      if (!validation.valid) {
        setPromptError(validation.error);
        // Scroll to the prompt field to show error
        const promptElement = document.querySelector('textarea[placeholder*="Enter your requirement"]');
        if (promptElement) {
          promptElement.scrollIntoView({ behavior: 'smooth', block: 'center' });
          promptElement.focus();
        }
        return; // Stop generation
      }
      // Clear any existing error if validation passed
      setPromptError("");
    }
    
    setIsGenerating(true);
    
    try {
      // Original flow for connected sources
      // Get configured and connected sources
      const connectedSources = Object.keys(configuredSources).filter(k => {
        const status = sourceStatuses[k];
        return configuredSources[k] && status?.status === 'connected';
      });
      
      logger.log('═══════════════════════════════════════════════════════');
      logger.log('🎯 STRICT SELECTION MODE: Test Generation Started');
      logger.log('═══════════════════════════════════════════════════════');
      logger.log('📊 Connected sources:', connectedSources);
      logger.log('📝 User prompt:', prompt);
      logger.log('🧪 Selected test types:', selectedTestTypes);
      logger.log('🎯 Generation mode:', generationMode);
      
      // 🎯 SMART SOURCE DETECTION: Determine which source has selected files
      let activeSource = null;
      let hasAzureSearchSelection = false;
      let hasSharePointSelection = false;
      
      // Check Azure Search selections
      if (connectedSources.includes('azuresearch')) {
        const azureSearchDocs = sourceFiles.azuresearch || [];
        const selectedAzureFiles = azureSearchDocs.filter(doc => selectedFiles[doc.id]);
        hasAzureSearchSelection = selectedAzureFiles.length > 0;
        if (hasAzureSearchSelection) {
          activeSource = 'azuresearch';
          logger.log('[SOURCE DETECTION] Azure Search has', selectedAzureFiles.length, 'selected files');
        }
      }
      
      // Check SharePoint selections
      if (connectedSources.includes('sharepoint')) {
        hasSharePointSelection = selectedSharePointFiles.size > 0 || selectedSharePointFolders.size > 0;
        if (hasSharePointSelection && !activeSource) {
          activeSource = 'sharepoint';
          logger.log('[SOURCE DETECTION] SharePoint has selections');
        }
      }
      
      logger.log('[SOURCE DETECTION] Active source:', activeSource);
      logger.log('[SOURCE DETECTION] Azure Search selected:', hasAzureSearchSelection);
      logger.log('[SOURCE DETECTION] SharePoint selected:', hasSharePointSelection);
      
      // 🔥 AZURE SEARCH: Use dedicated Azure Search + Azure OpenAI endpoint
      if (activeSource === 'azuresearch') {
        logger.log('\n[AZURE SEARCH] Detected Azure Search connection - using Azure OpenAI generation');
        logger.log('[AZURE SEARCH] Selected test types:', selectedTestTypes);
        logger.log('[AZURE SEARCH] Documents available:', sourceFiles.azuresearch?.length || 0);
        
        // Validate: need at least one test category
        if (selectedTestTypes.length === 0) {
          alert('⚠️ Please select at least one test category to generate tests.');
          setIsGenerating(false);
          return;
        }
        
        // Get available Azure Search documents  
        const azureSearchDocs = sourceFiles.azuresearch || [];
        logger.log('[AZURE SEARCH] Total documents available:', azureSearchDocs.length);
        logger.log('[AZURE SEARCH] All documents:', azureSearchDocs.map(d => ({ id: d.id, name: d.name })));
        logger.log('[AZURE SEARCH] selectedFiles state:', selectedFiles);
        
        // 🎯 Filter to only selected documents from the Data Sources page
        let selectedDocNames = [];
        
        // Check which Azure Search files are selected via checkboxes
        const selectedAzureFiles = azureSearchDocs.filter(doc => {
          const isSelected = selectedFiles[doc.id];
          logger.log(`[AZURE SEARCH] Document "${doc.name}" (id: ${doc.id}) selected:`, isSelected);
          return isSelected;
        });
        
        logger.log('[AZURE SEARCH] Filtered selected files:', selectedAzureFiles.length);
        
        if (selectedAzureFiles.length > 0) {
          // User has selected specific files - use only those
          selectedDocNames = selectedAzureFiles.map(doc => doc.name);
          logger.log(`[AZURE SEARCH] ✅ Using ${selectedDocNames.length} selected document(s):`, selectedDocNames);
        } else {
          // No files selected - alert user
          alert('⚠️ Please select at least one document from the Data Sources page to generate tests.');
          setIsGenerating(false);
          return;
        }
        
        const requestBody = {
          connection_name: 'azuresearch',
          query: '*', // Get all documents initially
          selected_categories: selectedTestTypes,
          additional_context: prompt || 'Generate comprehensive test cases based on document content',
          max_tests_per_category: 5,
          top_documents: 50,  // Increased to ensure we get all relevant snippets
          selected_documents: selectedDocNames  // Send only selected document names
        };
        
        logger.log('[AZURE SEARCH] Calling /api/azure-search/generate-tests');
        logger.log('[AZURE SEARCH] Request:', requestBody);
        
        const response = await fetch('http://localhost:5000/api/azure-search/generate-tests', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(requestBody)
        });
        
        if (!response.ok) {
          const errorData = await response.json();
          throw new Error(errorData.detail || `API error: ${response.status}`);
        }
        
        const result = await response.json();
        
        logger.log('[AZURE SEARCH] Response received');
        logger.log('[AZURE SEARCH] Success:', result.success);
        logger.log('[AZURE SEARCH] Generated:', result.generated);
        logger.log('[AZURE SEARCH] Test cases:', result.test_cases?.length);
        
        if (result.success && result.test_cases && result.test_cases.length > 0) {
          setGeneratedTests(result.test_cases);
          logger.log(`✅ Generated ${result.test_cases.length} tests using Azure OpenAI`);
          
          alert(`✅ Generated ${result.test_cases.length} test cases using Azure OpenAI!\n\n📄 Based on ${result.summary?.documents_used || 0} documents\n📋 Categories: ${result.summary?.categories_processed || 0}\n\n Navigate to "Review Tests" to view and approve the generated tests.`);
        } else {
          const errorMsg = result.error || 'No tests generated';
          logger.log('[AZURE SEARCH] Error:', errorMsg);
          alert(`⚠️ Test generation failed:\n\n${errorMsg}\n\nCheck console for details.`);
        }
        
        setIsGenerating(false);
        return; // Exit early for Azure Search
      }
      
      // CHECKPOINT 1: Log current selection state
      logger.log('\n[CHECKPOINT 1] Current Selection State');
      logger.log('[CHECKPOINT 1] selectedSharePointFiles.size:', selectedSharePointFiles.size);
      logger.log('[CHECKPOINT 1] selectedSharePointFiles IDs:', Array.from(selectedSharePointFiles));
      logger.log('[CHECKPOINT 1] selectedSharePointFolders.size:', selectedSharePointFolders.size);
      logger.log('[CHECKPOINT 1] selectedSharePointFolders paths:', Array.from(selectedSharePointFolders));
      const selectionSummary = getSelectionSummary();
      
      // STRICT ENFORCEMENT: Initialize empty array, NO fallback to all files
      let selectedFileIds = [];
      let selectedFileDetails = [];
      
      if (connectedSources.includes('sharepoint')) {
        logger.log('\n[SHAREPOINT PROCESSING] Processing SharePoint selections...');
        
        // DON'T refresh - it might clear selections or change IDs
        // Use current cached data instead
        logger.log('[SHAREPOINT PROCESSING] Using current cached file tree');
        logger.log('[SHAREPOINT PROCESSING] File tree size:', flattenFileTree(sharePointFolderTree).length);
        
        logger.log('[SHAREPOINT PROCESSING] Validating selection...');
        
        // Get ONLY validated selected files - NO fallback (this auto-removes stale IDs)
        const validatedSharePointFiles = getValidatedSelectedFiles();
        
        logger.log(`[SHAREPOINT PROCESSING] Validation result: ${validatedSharePointFiles.length} files`);
        
        // Check if validation removed stale IDs (validatedFiles is less than selected)
        if (selectedSharePointFiles.size > validatedSharePointFiles.length) {
          const staleCount = selectedSharePointFiles.size - validatedSharePointFiles.length;
          console.warn(`[SHAREPOINT PROCESSING] ⚠️ Detected ${staleCount} stale file IDs`);
          
          if (validatedSharePointFiles.length === 0) {
            console.error('[SHAREPOINT PROCESSING] ❌ ALL FILES WERE STALE - ABORTING');
            setIsGenerating(false);
            alert(`⚠️ SELECTION ERROR\n\nThe files you selected are no longer available in SharePoint.\n\n✅ QUICK FIX:\n1. Click "🗑️ Clear" button below file list\n2. Navigate to a SharePoint folder again\n3. Re-select files with checkboxes\n4. Try generating tests again`);
            return; // HARD STOP
          }
          
          // AUTO-PROCEED: Some files are valid - automatically continue with valid files
          console.warn(`[SHAREPOINT PROCESSING] ⚠️ Auto-removing ${staleCount} stale file(s)`);
          logger.log(`[SHAREPOINT PROCESSING] ✅ Proceeding with ${validatedSharePointFiles.length} valid file(s)`);
          logger.log(`[SHAREPOINT PROCESSING] Valid files:`, validatedSharePointFiles.map(f => f.name));
          
          // Note: Stale IDs were already auto-removed by getValidatedSelectedFiles()
          // No user intervention needed - continue with generation
        }
        
        // FLEXIBLE MODE: Validate files but allow empty selection (fallback to all files)
        validateSelectedFiles(); // Just check validity, don't enforce selection requirement
        
        // FLEXIBLE MODE: If no valid files in selection, use ALL available files
        if (validatedSharePointFiles.length === 0) {
          console.warn('[SHAREPOINT FLEXIBLE MODE] ⚠️ No valid selected files - checking if we should use all files');
          
          // Check if user had made selections (which turned out stale)
          const hasSelections = selectedSharePointFiles.size > 0 || selectedSharePointFolders.size > 0;
          
          if (hasSelections) {
            // User selected files but they're all stale - use all available files instead
            console.warn('[SHAREPOINT FLEXIBLE MODE] Stale selections detected - falling back to ALL available files');
            const allFiles = flattenFileTree(sharePointFolderTree).filter(f => !f.isFolder && isValidFileType(f.name));
            if (allFiles.length > 0) {
              validatedSharePointFiles.length = 0; // Clear array
              validatedSharePointFiles.push(...allFiles); // Add all files
              logger.log(`[SHAREPOINT FLEXIBLE MODE] ✅ Using ${allFiles.length} available files`);
            } else {
              console.warn('[SHAREPOINT FLEXIBLE MODE] ⚠️ No files available in SharePoint - will generate source-level tests');
              // Don't block - allow source-level test generation
            }
          } else {
            // User made no selection at all - try to use all available files
            logger.log('[SHAREPOINT FLEXIBLE MODE] No selection made - checking for available files');
            const allFiles = flattenFileTree(sharePointFolderTree).filter(f => !f.isFolder && isValidFileType(f.name));
            if (allFiles.length > 0) {
              validatedSharePointFiles.push(...allFiles);
              logger.log(`[SHAREPOINT FLEXIBLE MODE] ✅ Using ${allFiles.length} available files`);
            } else {
              console.warn('[SHAREPOINT FLEXIBLE MODE] ⚠️ No files available - will generate source-level tests');
              // Don't block - allow source-level test generation
            }
          }
        }
        
        selectedFileIds = validatedSharePointFiles.map(f => f.id);
        selectedFileDetails = validatedSharePointFiles;
        
        logger.log(`[SHAREPOINT PROCESSING] ✅ ${validatedSharePointFiles.length} files ready for generation`);
        logger.log('[SHAREPOINT PROCESSING] File IDs:', selectedFileIds);
        logger.log('[SHAREPOINT PROCESSING] File names:', validatedSharePointFiles.map(f => f.name));
        logger.log('[SHAREPOINT PROCESSING] File types:', [...new Set(validatedSharePointFiles.map(f => f.name.substring(f.name.lastIndexOf('.'))))]);
      }
      
      // FLEXIBLE MODE: Allow generation even without files (source-level tests)
      if (selectedFileIds.length === 0) {
        console.warn('[FLEXIBLE MODE] ⚠️ No specific files selected - generating source-level test cases');
        logger.log('[FLEXIBLE MODE] Connected sources:', connectedSources);
        logger.log('[FLEXIBLE MODE] Will generate general test cases for:', connectedSources.join(', '));
        // Continue with empty file list - backend will generate source-level tests
      }
      
      logger.log(`\n${'='*80}`);
      logger.log(`[FLEXIBLE MODE] ✅ VERIFICATION PASSED`);
      logger.log(`${'='*80}`);
      logger.log(`[FLEXIBLE MODE] Total files to process: ${selectedFileIds.length}`);
      logger.log(`[FLEXIBLE MODE] File IDs for API: ${JSON.stringify(selectedFileIds)}`);
      logger.log(`[FLEXIBLE MODE] Source type: SharePoint`);
      logger.log(`[FLEXIBLE MODE] Selection method: ${selectedSharePointFiles.size > 0 || selectedSharePointFolders.size > 0 ? 'User selection' : 'All available files (no selection)'}`);
      
      // Prepare test type details with checklists
      const testTypeDetails = selectedTestTypes.map(typeId => {
        const testType = TEST_TYPES.find(t => t.id === typeId);
        const checklist = TEST_CHECKLISTS[typeId] || [];
        return {
          id: typeId,
          name: testType?.name || typeId,
          description: testType?.desc || '',
          checklist: checklist
        };
      });
      
      // Build category_checklist mapping (CRITICAL: This connects Test Type → Checklist)
      const category_checklist = {};
      selectedTestTypes.forEach(typeId => {
        const checklist = TEST_CHECKLISTS[typeId] || [];
        category_checklist[typeId] = checklist;
      });
      
      logger.log('\n[TEST CONFIGURATION]');
      logger.log(`[TEST CONFIGURATION] Test types selected: ${selectedTestTypes.length}`);
      logger.log('[TEST CONFIGURATION] Categories:', testTypeDetails.map(t => t.name));
      logger.log('[TEST CONFIGURATION] Checklist mapping:', Object.keys(category_checklist).map(k => 
        `${k}: ${category_checklist[k].length} items`
      ));
      
      // SOURCE-SPECIFIC CONFIGURATION: Define test focus based on source type
      const sourceSpecificConfig = {
        sharepoint: {
          focus: ['document_validation', 'data_integrity', 'schema_validation', 'file_access', 'content_extraction'],
          avoid: ['code_testing', 'compilation', 'unit_tests', 'git_operations'],
          test_scenarios: ['positive', 'negative', 'edge_case', 'security', 'performance']
        },
        github: {
          focus: ['code_quality', 'pr_validation', 'branch_management', 'commit_history'],
          avoid: ['document_validation', 'spreadsheet_processing'],
          test_scenarios: ['positive', 'negative', 'integration']
        },
        jira: {
          focus: ['workflow', 'ticket_management', 'status_transitions', 'field_validation'],
          avoid: ['file_processing', 'code_testing'],
          test_scenarios: ['positive', 'negative', 'workflow']
        },
        azure: {
          focus: ['pipeline', 'deployment', 'artifact_management', 'work_item_tracking'],
          avoid: ['document_processing', 'spreadsheet_validation'],
          test_scenarios: ['positive', 'negative', 'integration']
        }
      };
      
      const primarySource = connectedSources[0] || 'sharepoint';
      const sourceConfig = sourceSpecificConfig[primarySource] || sourceSpecificConfig.sharepoint;
      
      logger.log('\n[SOURCE-SPECIFIC CONFIG]');
      logger.log(`[SOURCE-SPECIFIC CONFIG] Primary source: ${primarySource}`);
      logger.log(`[SOURCE-SPECIFIC CONFIG] Test focus areas:`, sourceConfig.focus);
      logger.log(`[SOURCE-SPECIFIC CONFIG] Avoiding scenarios:`, sourceConfig.avoid);
      logger.log(`[SOURCE-SPECIFIC CONFIG] Test scenarios:`, sourceConfig.test_scenarios);
      
      // Build intelligent, context-aware prompt with FILE-LEVEL SCOPING
      const intelligentPrompt = buildIntelligentPrompt(connectedSources, selectedTestTypes, prompt, selectedFileDetails);
      logger.log('[INTELLIGENT PROMPT] Built context-aware prompt with file-level scoping');
      logger.log('[INTELLIGENT PROMPT] Sources:', connectedSources);
      logger.log('[INTELLIGENT PROMPT] Selected files:', selectedFileDetails.length);
      logger.log('[INTELLIGENT PROMPT] File names:', selectedFileDetails.map(f => f.name));
      logger.log('[INTELLIGENT PROMPT] Test types:', selectedTestTypes.length);
      logger.log('[INTELLIGENT PROMPT] Depth:', testDepth);
      logger.log('[INTELLIGENT PROMPT] Features:', {
        negative: includeNegativeScenarios,
        edge: includeEdgeCases,
        security: includeSecurityTests,
        performance: includePerformanceTests
      });
      
      // Choose API endpoint based on generation mode and active source
      // 🎯 USE SHAREPOINT + AZURE OPENAI if SharePoint is active source
      let apiEndpoint;
      if (activeSource === 'sharepoint') {
        // Use SharePoint + Azure OpenAI endpoint for document-aware generation
        apiEndpoint = 'http://localhost:5000/api/sharepoint/generate-tests-ai';
        logger.log('[ENDPOINT SELECTION] Using SharePoint + Azure OpenAI endpoint');
      } else {
        // Use integrated generation for other sources
        apiEndpoint = 'http://localhost:5000/api/tests/generate-integrated';
        logger.log('[ENDPOINT SELECTION] Using integrated generation endpoint');
      }
      
      // 🔧 DEMO MODE FIX: If no files selected, use demo files for testing
      let effectiveFileDetails = selectedFileDetails;
      if (effectiveFileDetails.length === 0) {
        console.warn('[DEMO MODE] No files selected - using demo files for testing');
        effectiveFileDetails = [
          { 
            name: 'Software_Testing_Guide.docx', 
            path: '/Demo Documents/Software_Testing_Guide.docx',
            id: 'demo-file-001',
            extension: 'docx'
          },
          {
            name: 'RAG_Testing_Procedures.pdf',
            path: '/Demo Documents/RAG_Testing_Procedures.pdf', 
            id: 'demo-file-002',
            extension: 'pdf'
          },
          {
            name: 'Test_Automation_Best_Practices.docx',
            path: '/Demo Documents/Test_Automation_Best_Practices.docx',
            id: 'demo-file-003',
            extension: 'docx'
          }
        ];
        logger.log('[DEMO MODE] Using demo files:', effectiveFileDetails.map(f => f.name));
      }
      
      // Build selected_sources array
      const selected_sources = [{
        type: "SharePoint", // or detect from connectedSources
        files: effectiveFileDetails.map(f => ({
          name: f.name,
          path: f.path || f.name,
          extension: f.extension || f.name.split('.').pop()
        }))
      }];
      
      // Build request body based on endpoint
      let requestBody;
      if (activeSource === 'sharepoint') {
        // SharePoint + Azure OpenAI endpoint format
        requestBody = {
          selected_sources: selected_sources,
          selected_categories: selectedTestTypes,
          additional_context: prompt || intelligentPrompt || "Generate comprehensive test cases based on document content",
          max_tests_per_category: 5
        };
        logger.log('\n[SHAREPOINT + AZURE OPENAI MODE] 🤖 Document-Aware AI Generation');
      } else {
        // Integrated generation format
        requestBody = {
          selected_sources: selected_sources,
          selected_test_types: selectedTestTypes,
          category_checklist: category_checklist,
          additional_context: prompt || intelligentPrompt || "Generate comprehensive test cases for RAG system validation",
          generation_mode: generationMode,
          count: 5
        };
        logger.log('\n[INTEGRATED MODE] 🔗 Source → Category → Checklist → Test Case');
      }
      logger.log(`[INTEGRATED] Endpoint: ${apiEndpoint}`);
      logger.log(`[INTEGRATED] Data Sources: ${selected_sources.length}`);
      logger.log(`[INTEGRATED] Files: ${selectedFileDetails.length}`);
      logger.log(`[INTEGRATED] Test Types: ${selectedTestTypes.length}`);
      logger.log(`[INTEGRATED] Checklist Categories: ${Object.keys(category_checklist).length}`);
      logger.log('[INTEGRATED] File names:', selectedFileDetails.map(f => f.name));
      logger.log('[INTEGRATED] Test categories:', selectedTestTypes);
      logger.log('[INTEGRATED] Checklist summary:', Object.entries(category_checklist).map(([k, v]) => 
        `${k}=${v.length} items`
      ));
      
      // Call backend API for test generation
      logger.log('[API CALL] Sending request to backend...');
      const response = await fetch(apiEndpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(requestBody)
      });
      
      logger.log(`[API CALL] Response status: ${response.status} ${response.statusText}`);
      
      if (!response.ok) {
        throw new Error(`API error: ${response.status}`);
      }
      
      const result = await response.json();
      
      logger.log('[API RESPONSE] Received response from backend');
      logger.log(`[API RESPONSE] Success: ${result.success}`);
      logger.log(`[API RESPONSE] Test cases generated: ${result.test_cases?.length || 0}`);
      
      if (result.coverage_report) {
        logger.log(`[API RESPONSE] Coverage: ${result.coverage_report.coverage_percentage?.toFixed(1)}%`);
        logger.log(`[API RESPONSE] Checklist items covered: ${result.coverage_report.covered_items}/${result.coverage_report.total_checklist_items}`);
      }
      
      if (result.success && result.test_cases) {
        logger.log(`\n✅ Generated ${result.test_cases.length} integrated tests (Source → Category → Checklist)`);
        logger.log('📊 Summary:', result.metadata);
        
        // STRICT VERIFICATION: Ensure tests are from selected files only
        if (result.test_cases.length > 0) {
          const testSourceFiles = [...new Set(result.test_cases.map(t => t.source_file).filter(Boolean))];
          const selectedFileNames = selectedFileDetails.map(f => f.name);
          
          logger.log('\n' + '='.repeat(80));
          logger.log('VERIFICATION: CONFIRMING TESTS MATCH SELECTION');
          logger.log('='.repeat(80));
          logger.log(`[VERIFICATION] Tests generated: ${result.test_cases.length}`);
          logger.log(`[VERIFICATION] Test source files: ${testSourceFiles.length}`);
          logger.log('[VERIFICATION] Test files:', testSourceFiles);
          logger.log(`[VERIFICATION] Selected files: ${selectedFileNames.length}`);
          logger.log('[VERIFICATION] Selected file names:', selectedFileNames);
          
          // Check if any test refers to unselected files
          const unauthorizedTests = result.test_cases.filter(test => {
            if (!test.source_file) return false;
            return !selectedFileNames.some(name => test.source_file.includes(name));
          });
          
          if (unauthorizedTests.length > 0) {
            console.error(`[VERIFICATION] ⚠️ WARNING: ${unauthorizedTests.length} tests refer ton unselected files!`);
            console.error('[VERIFICATION] Unauthorized test sources:', unauthorizedTests.map(t => t.source_file));
          } else {
            logger.log('[VERIFICATION] ✅ All tests are from selected files only');
          }
          logger.log('='.repeat(80));
        }
        
        // Additional RAG-specific verification
        if (generationMode === 'rag' && result.test_cases.length > 0) {
          const testSourceFiles = [...new Set(result.test_cases.map(t => t.source_file))];
          logger.log('[VERIFICATION] Test source files:', testSourceFiles);
          logger.log('[VERIFICATION] Original selection:', selectedFileDetails.map(f => f.name));
        }
        
        if (result.test_cases.length === 0) {
          console.warn('[API RESPONSE] ⚠️ No tests generated');
          console.warn('[DEBUG] Backend Summary:', result.summary);
          console.warn('[DEBUG] Backend Errors:', result.errors);
          
          let errorMessage = 'No tests were generated. This might happen if:\n\n';
          
          // Check for specific errors from backend
          if (result.summary && result.summary.errors && result.summary.errors.length > 0) {
            const errors = result.summary.errors;
            for (const err of errors) {
              if (err.error && err.error.includes('No files matched')) {
                errorMessage += '❌ Selected file IDs don\'t match current SharePoint files\n';
                errorMessage += '   → Your files may have been moved/deleted in SharePoint\n';
                errorMessage += '   → File IDs from previous session are stale\n\n';
                errorMessage += '✅ EASY FIX:\n';
                errorMessage += '   1. Look for the "🗑️ Clear" button at bottom of file list\n';
                errorMessage += '   2. Click it to clear old selections\n';
                errorMessage += '   3. Click on a SharePoint folder to refresh file list\n';
                errorMessage += '   4. Re-select files with checkboxes\n';  
                errorMessage += '   5. Generate tests again\n\n';
              } else if (err.error && err.error.includes('extraction')) {
                errorMessage += '❌ File extraction failed\n';
                errorMessage += '   → Check file format is supported (.xlsx, .csv, .json, .xml, .docx, .pdf, .txt)\n\n';
              } else {
                errorMessage += `❌ ${err.error}\n\n`;
              }
            }
          } else {
            errorMessage += '• Selected files could not be processed\n';
            errorMessage += '• File extraction failed\n';
            errorMessage += '• No valid content found in selected files\n';
            errorMessage += '• Backend could not retrieve source data\n\n';
            errorMessage += '💡 Try these steps:\n';
            errorMessage += '1. Re-browse the SharePoint folder to refresh file list\n';
            errorMessage += '2. Re-select your files (click checkboxes again)\n';
            errorMessage += '3. Ensure you selected at least one test type category\n';
            errorMessage += '4. Click Generate Tests again\n';
          }
          
          errorMessage += '\nCheck the browser console and backend logs for more details.';
          alert(errorMessage);
          return;
        }
        
        // Transform API response to UI format
        logger.log('[TRANSFORM] Converting API response to UI format...');
        
        // 🔥 DEBUG: Log first test case to verify split
        if (result.test_cases && result.test_cases.length > 0) {
          console.log('🔍 DEBUG - First test case from API:', {
            test_scenario: result.test_cases[0].test_scenario,
            description: result.test_cases[0].description,
            test_case: result.test_cases[0].test_case
          });
        }
        
        let tests = result.test_cases.map((test, idx) => {
          // 🔥 DEBUG: Log raw test data from API
          if (idx === 0) {
            console.log('🔍 RAW API DATA - First test:', {
              sample_data: test.sample_data,
              test_data: test.test_data,
              sample_test_data: test.sample_test_data,
              all_keys: Object.keys(test)
            });
          }
          
          // 🔥 Map category ID to category NAME for consistency with pre-generated tests
          const getCategoryName = (catId) => {
            if (!catId) return test.type_name || test.type || 'General';
            const testType = TEST_TYPES.find(t => t.id === catId || t.name === catId);
            return testType ? testType.name : catId;
          };

          const mappedTest = {
          id: test.tc_id || test.id || `test-${idx}`,
          tc_id: test.tc_id || test.id,
          type: getCategoryName(test.category) || test.type_name || test.type,
          prompt: prompt || "Test generation",
          status: "pending",
          category: getCategoryName(test.category), // 🔥 FIXED: Map to category NAME
          test_scenario: test.test_scenario || '',  // 🔥 NEW: Test Scenario field
          description: test.description || '',  // 🔥 Test Case field
          test_case: test.test_case || test.description,
          steps: test.steps,
          sample_data: test.sample_data || test.test_data || test.sample_test_data,  // 🔥 FIX: Try all field names
          test_data: test.test_data || test.sample_test_data || test.sample_data,  // 🔥 NEW: Also map test_data
          expected_result: test.expected_result || test.expected,
          source: test.source || test.source_hierarchy,  // 🔥 Hierarchical source
          source_hierarchy: test.source_hierarchy,  // 🔥 Also keep as separate field
          source_type: test.source_type,
          source_id: test.source_id,
          test_type: test.test_type,
          priority: test.priority,
          severity: test.severity,
          // 📄 CITATION / GROUNDING FIELDS
          citations: test.citations || [],
          has_citations: test.has_citations || false,
          citation_summary: test.citation_summary || 'No citations available',
          // RAG-specific fields
          source_file: test.source_file,
          source_file_path: test.source_file_path,
          file_type: test.file_type,
          content_context: test.content_context,
          validation_focus: test.validation_focus,
          dependencies: test.dependencies,
          test_data_source: test.test_data_source,
          traceability: test.traceability,
          // Original format for compatibility
          checks: test.steps && Array.isArray(test.steps) ? test.steps : []
        };
        
        // 🔍 DEBUG: Log mapped test data
        if (idx === 0) {
          console.log('🔍 MAPPED TEST DATA - First test:', {
            sample_data: mappedTest.sample_data,
            test_data: mappedTest.test_data,
            has_citations: mappedTest.has_citations,
            citations_count: mappedTest.citations?.length || 0
          });
        }
        
        return mappedTest;
        });
        
        // 🛡️ VALIDATION & FILTERING: Ensure quality and relevance
        logger.log('[VALIDATION] Starting test case validation...');
        const originalCount = tests.length;
        
        // 1. Filter out tests for unselected sources (relaxed for integrated tests)
        const allowedSources = connectedSources.map(s => s.toLowerCase());
        tests = tests.filter(test => {
          // Skip source validation for integrated tests
          if (test.source_type === 'integrated_checklist_based' || test.checklist_reference) {
            return true; // Keep all integrated tests
          }
          
          const testSource = (test.source_type || test.source_id || '').toLowerCase();
          const isValid = allowedSources.some(src => testSource.includes(src));
          if (!isValid) {
            console.warn(`[VALIDATION] Removed test "${test.tc_id}" - source mismatch (got: ${testSource})`);
          }
          return isValid;
        });
        logger.log(`[VALIDATION] Source filtering: ${originalCount} → ${tests.length} tests`);
        
        // 2. Remove duplicates (same test case description)
        const seen = new Set();
        tests = tests.filter(test => {
          const key = `${test.test_case}-${test.category}`.toLowerCase();
          if (seen.has(key)) {
            console.warn(`[VALIDATION] Removed duplicate: "${test.test_case}"`);
            return false;
          }
          seen.add(key);
          return true;
        });
        logger.log(`[VALIDATION] Deduplication: ${tests.length} unique tests`);
        
        // 3. Validate required fields
        tests = tests.filter(test => {
          if (!test.test_case || !test.steps || !test.expected_result) {
            console.warn(`[VALIDATION] Removed incomplete test: ${test.tc_id}`);
            return false;
          }
          return true;
        });
        logger.log(`[VALIDATION] Completeness check: ${tests.length} complete tests`);
        
        // 4. Validate against generic placeholders (relaxed for integrated tests)
        tests = tests.filter(test => {
          // Skip this validation for integrated tests (they have structured sample_data)
          if (test.source_type === 'integrated_checklist_based' || test.checklist_reference) {
            return true; // Keep all integrated tests
          }
          
          const hasGenericData = 
            (test.sample_data && typeof test.sample_data === 'string' && 
             (test.sample_data.toLowerCase().includes('test file') || 
              test.sample_data.toLowerCase().includes('sample data') ||
              test.sample_data === 'N/A' ||
              test.sample_data.trim() === ''));
          
          if (hasGenericData) {
            console.warn(`[VALIDATION] Removed test with generic data: "${test.tc_id}"`);
            return false;
          }
          return true;
        });
        logger.log(`[VALIDATION] Generic data filter: ${tests.length} realistic tests`);
        
        // 5. 🔥 CRITICAL: Validate tests reference selected files (if files were selected)
        if (selectedFileDetails.length > 0) {
          const selectedFileNames = selectedFileDetails.map(f => f.name.toLowerCase());
          console.log('[VALIDATION DEBUG] selectedFileDetails:', selectedFileDetails.map(f => f.name));
          console.log('[VALIDATION DEBUG] selectedFileNames:', selectedFileNames);
          console.log('[VALIDATION DEBUG] Total tests before file validation:', tests.length);
          
          tests = tests.filter(test => {
            // For integrated tests, check the source_file property directly
            if (test.source_file) {
              const testSourceFile = test.source_file.toLowerCase();
              console.log('[VALIDATION DEBUG] Checking test source_file:', testSourceFile);
              const referencesSelectedFile = selectedFileNames.some(fileName => {
                const fileBaseName = fileName.replace(/\.[^/.]+$/, '').toLowerCase();
                const matches = testSourceFile.includes(fileName.toLowerCase()) || testSourceFile.includes(fileBaseName);
                console.log(`[VALIDATION DEBUG] Comparing "${testSourceFile}" with "${fileName}" or "${fileBaseName}": ${matches}`);
                return matches;
              });
              
              if (!referencesSelectedFile) {
                console.warn(`[VALIDATION] Removed test "${test.tc_id}" - source_file doesn't match selected files`);
                console.warn(`[VALIDATION] Test source_file: ${test.source_file}`);
                console.warn(`[VALIDATION] Selected files: ${selectedFileNames.join(', ')}`);
              }
              
              return referencesSelectedFile;
            }
            
            // Fallback: Check if test content references selected file (for legacy tests)
            const testText = `${test.test_case} ${test.steps} ${test.sample_data}`.toLowerCase();
            
            const referencesSelectedFile = selectedFileNames.some(fileName => {
              // Remove file extension for matching
              const fileBaseName = fileName.replace(/\.[^/.]+$/, '');
              return testText.includes(fileName) || testText.includes(fileBaseName);
            });
            
            if (!referencesSelectedFile) {
              console.warn(`[VALIDATION] Removed test "${test.tc_id}" - does not reference any selected file`);
              console.warn(`[VALIDATION] Selected files: ${selectedFileNames.join(', ')}`);
              console.warn(`[VALIDATION] Test content: ${test.test_case}`);
            }
            
            return referencesSelectedFile;
          });
          logger.log(`[VALIDATION] File-scoping filter: ${tests.length} tests reference selected files`);
        }
        
        logger.log(`[VALIDATION] ✅ Final count: ${tests.length} validated test cases (filtered ${originalCount - tests.length} invalid)`);
        
        // 🔥 ENTERPRISE: Add source, status, and timestamps to AI-generated tests
        tests = tests.map(test => ({
          ...test,
          source: test.source || "AI",
          status: test.status || "AI Generated",
          created_at: test.created_at || new Date().toISOString(),
          modified_at: test.modified_at || new Date().toISOString()
        }));
        
        setGeneratedTests(tests);
        logger.log('✅ Tests stored in state:', tests.length);
        
        // 🎯 Navigate to Review Tests page after generation
        setTimeout(() => {
          alert(`✅ Generated ${tests.length} test cases successfully!\n\n📋 Navigate to "Review Tests" to approve tests before execution.`);
        }, 500);
      } else {
        // 🔥 NEW: Handle backend validation errors
        console.error('❌ API returned unexpected format or validation error:', result);
        if (result.error && result.message) {
          // Backend sent a validation error (e.g., invalid prompt)
          setPromptError(result.message);
          // Scroll to prompt field
          const promptElement = document.querySelector('textarea[placeholder*="Enter your requirement"]');
          if (promptElement) {
            promptElement.scrollIntoView({ behavior: 'smooth', block: 'center' });
            promptElement.focus();
          }
        } else {
          alert('Failed to generate tests. Check console for details.');
        }
      }
    } catch (error) {
      console.error('❌ Error generating tests:', error);
      alert(`Error generating tests: ${error.message}\n\nMake sure backend is running on port 5000.`);
    } finally {
      setIsGenerating(false);
    }
  };

  const executeTests = async () => {
    setExecutionStatus("running");
    setExecutionResults([]);
    
    try {
      logger.log('🎯 Starting test execution...');
      logger.log(`📊 Selected tests: ${Object.values(selectedTests).filter(Boolean).length}`);
      
      // Build available tests from component state (same logic as renderExecutePage)
      const transformedGeneratedTests = generatedTests.map((test, idx) => ({
        id: test.id || `AI-${idx + 1}`,
        title: test.test_case || test.description || test.prompt || "AI Generated Test",
        description: test.test_case || test.description || test.prompt || "AI-generated test case",
        testType: getCategoryName(test.category) || test.type || "AI-Generated",
        categories: [getCategoryName(test.category) || test.type || "AI-Generated"],
        priority: test.priority || "High",
        severity: test.severity || "High",
        steps: test.steps || "Test steps",
        sampleData: test.sample_data || test.prompt || "Generated test data",
        expectedResult: test.expected_result || "Test should pass"
      }));
      
      const transformedDetailedTests = detailedTestCases.map((test, idx) => ({
        id: test.id || `DT-${idx + 1}`,
        title: test.test_case || test.scenario || test.description || "Detailed Test Scenario",
        description: test.test_case || test.description || `${test.checklistItem || ''} - ${test.testType} test case`,
        testType: getCategoryName(test.category) || "Detailed",
        categories: [getCategoryName(test.category) || "Detailed"],
        priority: test.priority || "High",
        severity: test.severity || "High",
        steps: test.steps || "Test steps",
        sampleData: test.sample_data || test.sampleData || "Test data",
        expectedResult: test.expected_result || test.expectedResult || "Test should pass"
      }));
      
      const allAvailableTests = activeTestCategory === "ai-generated" 
        ? [...transformedGeneratedTests, ...transformedDetailedTests]
        : TEST_CASES;
      
      // Get selected test cases
      const testsToExecute = allAvailableTests.filter(test => selectedTests[test.id]);
      
      if (testsToExecute.length === 0) {
        alert('Please select at least one test to execute');
        setExecutionStatus("idle");
        return;
      }
      
      logger.log(`[EXECUTE] Executing ${testsToExecute.length} tests`);
      
      // Call backend /execute endpoint
      const response = await fetch('http://localhost:5000/execute', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          test_cases: testsToExecute.map(test => ({
            test_id: test.id,
            title: test.title,
            description: test.description,
            test_case: test.description,
            expected_result: test.expectedResult,
            test_type: test.testType,
            category: test.categories ? test.categories[0] : 'General',
            steps: test.steps,
            sample_data: test.sampleData
          })),
          options: {
            model: 'phi3',
            parallel: false,
            use_llm: true
          }
        })
      });
      
      const result = await response.json();
      
      if (result.success && result.results) {
        logger.log(`[EXECUTE] ✅ Execution completed: ${result.results.length} results`);
        logger.log(`[EXECUTE] Pass rate: ${result.summary.pass_rate}%`);
        logger.log(`[EXECUTE] Passed: ${result.summary.passed}, Failed: ${result.summary.failed}`);
        
        // Transform results for display
        const displayResults = result.results.map((res, idx) => ({
          id: res.test_id || `result-${idx}`,
          testId: res.test_id,
          testCase: res.test_case,
          category: res.metadata?.category || 'Unknown',
          status: res.pass ? "passed" : "failed",
          pass: res.pass,
          score: res.score || 0,
          duration: (res.execution_time_seconds || 0) * 1000,
          query: res.query,
          response: res.response,
          expected: res.expected_result,
          issues: res.issues || [],
          reasoning: res.validation?.reasoning || '',
          execution_time: res.execution_time_seconds
        }));
        
        setExecutionResults(displayResults);
        setExecutionStatus("completed");
        
        // Store execution ID for report download
        if (result.execution_id) {
          localStorage.setItem('last_execution_id', result.execution_id);
        }
        
        // Switch to Results page
        setActivePage("results");
        
      } else {
        console.error('❌ Execution failed:', result);
        alert(`Execution failed: ${result.error || 'Unknown error'}`);
        setExecutionStatus("idle");
      }
      
    } catch (error) {
      console.error('❌ Error executing tests:', error);
      alert(`Error executing tests: ${error.message}\n\nMake sure backend is running on port 5000.`);
      setExecutionStatus("idle");
    }
  };

  const downloadExecutionReport = async () => {
    try {
      const executionId = localStorage.getItem('last_execution_id');
      
      if (!executionId) {
        alert('No execution report available. Please run tests first.');
        return;
      }
      
      logger.log(`[REPORT] Downloading report for execution: ${executionId}`);
      
      const response = await fetch(`http://localhost:5000/api/execute/report?execution_id=${executionId}`);
      
      if (response.ok) {
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `RAG_Test_Report_${executionId}_${new Date().toISOString().split('T')[0]}.xlsx`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
        
        logger.log('[REPORT] ✅ Report downloaded successfully');
      } else {
        const error = await response.json();
        alert(`Failed to download report: ${error.detail || 'Unknown error'}`);
      }
      
    } catch (error) {
      console.error('❌ Error downloading report:', error);
      alert(`Error downloading report: ${error.message}`);
    }
  };

  const oldExecuteTests = async () => {
    setExecutionStatus("running");
    
    // Simulate test execution
    for (let i = 0; i < generatedTests.length; i++) {
      await new Promise(resolve => setTimeout(resolve, 800));
      setExecutionResults(prev => [
        ...prev,
        {
          ...generatedTests[i],
          status: Math.random() > 0.2 ? "passed" : "failed",
          score: Math.floor(Math.random() * 30) + 70,
          duration: Math.floor(Math.random() * 3000) + 500,
        }
      ]);
    }
    
    setExecutionStatus("completed");
  };

  // Export to CSV Functions
  const exportToCSV = (data, filename) => {
    if (!data || data.length === 0) {
      alert('No data to export');
      return;
    }

    // Convert array of objects to CSV
    const headers = Object.keys(data[0]);
    const csvRows = [];
    
    // Add header row
    csvRows.push(headers.map(header => `"${header}"`).join(','));
    
    // Add data rows
    data.forEach(row => {
      const values = headers.map(header => {
        let value = row[header];
        
        // Handle arrays (like categories, steps)
        if (Array.isArray(value)) {
          value = value.join('; ');
        }
        
        // Handle objects
        if (typeof value === 'object' && value !== null) {
          value = JSON.stringify(value);
        }
        
        // Handle null/undefined
        if (value === null || value === undefined) {
          value = '';
        }
        
        // Escape quotes and wrap in quotes
        return `"${String(value).replace(/"/g, '""')}"`;
      });
      csvRows.push(values.join(','));
    });
    
    const csvContent = csvRows.join('\n');
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    const url = URL.createObjectURL(blob);
    
    link.setAttribute('href', url);
    link.setAttribute('download', filename);
    link.style.visibility = 'hidden';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  const exportGeneratedTestsToCSV = () => {
    const timestamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, -5);
    exportToCSV(generatedTests, `generated-tests-${timestamp}.csv`);
  };

  const exportDetailedTestsToCSV = () => {
    const timestamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, -5);
    exportToCSV(detailedTestCases, `detailed-tests-${timestamp}.csv`);
  };

  const exportCatalogTestsToCSV = (tests) => {
    const timestamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, -5);
    exportToCSV(tests, `test-catalog-${timestamp}.csv`);
  };

  // Azure Search Connection Functions
  const testAzureConnection = async () => {
    setIsTestingConnection(true);
    setConnectionStatus({ status: "testing", message: "Testing connection..." });
    
    try {
      const response = await fetch("http://localhost:5000/api/azure-search/test-connection", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          search_url: azureSearchUrl,
          api_key: azureApiKey,
          index_name: azureIndexName,
          connection_name: modal || "jira"
        })
      });
      
      const result = await response.json();
      setConnectionStatus(result);
      setIsTestingConnection(false);
      return result;
    } catch (error) {
      const errorResult = {
        status: "error",
        message: `Connection failed: ${error.message}`,
        details: "Make sure the backend server is running on port 5000"
      };
      setConnectionStatus(errorResult);
      setIsTestingConnection(false);
      return errorResult;
    }
  };

  const configureAzureConnection = async () => {
    setIsTestingConnection(true);
    
    try {
      const response = await fetch("http://localhost:5000/api/azure-search/configure", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          search_url: azureSearchUrl,
          api_key: azureApiKey,
          index_name: azureIndexName,
          connection_name: modal || "jira"
        })
      });
      
      const result = await response.json();
      
      if (result.status === "success") {
        setConfiguredSources(p => ({ ...p, [modal]: true }));
        setConnectionStatus({ status: "success", message: "Connected successfully!" });
        
        // Immediately fetch files after successful connection
        fetchSourceFiles(modal);
        
        // Trigger connection check for the configured source
        setTimeout(() => checkSourceConnection(modal), 500);
        setTimeout(() => setModal(null), 1500);
      } else {
        setConnectionStatus(result);
      }
      
      setIsTestingConnection(false);
    } catch (error) {
      setConnectionStatus({
        status: "error",
        message: `Configuration failed: ${error.message}`
      });
      setIsTestingConnection(false);
    }
  };
  
  const configureJiraDirectAPI = async () => {
    setIsTestingConnection(true);
    setConnectionStatus({ status: "testing", message: "Step 1/3: Testing Jira connection..." });
    
    try {
      // First test the connection
      const testResponse = await fetch("http://localhost:5000/api/jira/test-connection", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          jira_url: jiraUrl,
          email: jiraEmail,
          api_token: jiraApiToken,
          connection_name: "jira"
        })
      });
      
      const testResult = await testResponse.json();
      
      if (testResult.status === "success") {
        setConnectionStatus({ status: "testing", message: "Step 2/3: Saving configuration..." });
        
        // Now configure/save the connection
        const configResponse = await fetch("http://localhost:5000/api/jira/configure", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            jira_url: jiraUrl,
            email: jiraEmail,
            api_token: jiraApiToken,
            connection_name: "jira"
          })
        });
        
        const configResult = await configResponse.json();
        
        if (configResult.status === "success") {
          setConfiguredSources(p => ({ ...p, jira: true }));
          setConnectionStatus({ status: "testing", message: "Step 3/3: Loading recent issues..." });
          
          // Update status immediately (avoid redundant status check)
          setSourceStatuses(prev => ({
            ...prev,
            jira: { status: 'connected', message: '✅ Connected', timestamp: new Date() }
          }));
          
          // Fetch files immediately
          fetchSourceFiles("jira");
          
          setTimeout(() => {
            setConnectionStatus({ status: "success", message: "✓ Jira connected successfully!" });
          }, 500);
          setTimeout(() => {
            setIsTestingConnection(false);
            setModal(null);
          }, 1500);
        } else {
          setConnectionStatus(configResult);
          setIsTestingConnection(false);
        }
      } else {
        setConnectionStatus(testResult);
        setIsTestingConnection(false);
      }
      
    } catch (error) {
      setConnectionStatus({
        status: "error",
        message: `Connection failed: ${error.message}`
      });
      setIsTestingConnection(false);
    }
  };
  
  const testSharePointConnection = async () => {
    setIsTestingConnection(true);
    setConnectionStatus({ status: "testing", message: "Testing SharePoint connection..." });
    
    try {
      const requestBody = {
        site_url: sharePointSiteUrl,
        library_path: sharePointLibraryPath,
        auth_method: sharePointAuthMethod
      };
      
      if (sharePointAuthMethod === "oauth") {
        requestBody.tenant_id = sharePointTenantId;
        requestBody.client_id = sharePointClientId;
        requestBody.client_secret = sharePointClientSecret;
      } else {
        requestBody.username = sharePointUsername;
        requestBody.password = sharePointPassword;
      }
      
      const response = await fetch("http://localhost:5000/api/sharepoint/test-connection", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(requestBody)
      });

      const result = await response.json();
      setConnectionStatus(result);
      setIsTestingConnection(false);
      return result;
    } catch (error) {
      const errorResult = {
        status: "error",
        message: "Connection failed",
        details: error.message || "Unable to reach backend server. Make sure it's running on port 5000."
      };
      setConnectionStatus(errorResult);
      setIsTestingConnection(false);
      return errorResult;
    }
  };

  const saveSharePointConnection = async () => {
    try {
      const requestBody = {
        site_url: sharePointSiteUrl,
        library_path: sharePointLibraryPath,
        connection_name: "sharepoint",
        auth_method: sharePointAuthMethod
      };
      
      if (sharePointAuthMethod === "oauth") {
        requestBody.tenant_id = sharePointTenantId;
        requestBody.client_id = sharePointClientId;
        requestBody.client_secret = sharePointClientSecret;
      } else {
        requestBody.username = sharePointUsername;
        requestBody.password = sharePointPassword;
      }
      
      const response = await fetch("http://localhost:5000/api/sharepoint/configure", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(requestBody)
      });

      const result = await response.json();
      
      if (result.success || result.status === "success") {
        // Save configuration to localStorage
        const configToSave = {
          site_url: sharePointSiteUrl,
          library_path: sharePointLibraryPath,
          auth_method: sharePointAuthMethod
        };
        if (sharePointAuthMethod === 'oauth') {
          configToSave.tenant_id = sharePointTenantId;
          configToSave.client_id = sharePointClientId;
          configToSave.client_secret = sharePointClientSecret;
        } else {
          configToSave.username = sharePointUsername;
          configToSave.password = sharePointPassword;
        }
        
        setConfiguredSources(p => ({ ...p, sharepoint: true }));
        setModal(null);
        setConnectionStatus(null);
        
        // Update source status immediately to avoid redundant API calls
        setSourceStatuses(prev => ({
          ...prev,
          sharepoint: {
            status: 'connected',
            message: '✅ Connected successfully',
            timestamp: new Date()
          }
        }));
        
        // Fetch files and folder hierarchy in a single flow (no redundant calls)
        Promise.all([
          fetchSourceFiles('sharepoint'),
          fetchSharePointFolderHierarchy()
        ]).then(() => {
          console.log('[SharePoint] ✅ Files and folders loaded');
        });
        
        // No need for checkSourceConnection since we just connected successfully
      } else {
        setConnectionStatus({
          status: "error",
          message: "Failed to save connection",
          details: result.details || result.message
        });
      }
    } catch (error) {
      setConnectionStatus({
        status: "error",
        message: "Failed to save connection",
        details: error.message
      });
    }
  };

  // SharePoint File Type Validation
  const isValidFileType = (filename) => {
    if (!filename) return false;
    const extension = filename.toLowerCase().substring(filename.lastIndexOf('.'));
    
    // Skip if it's an excluded type
    if (EXCLUDED_FILE_TYPES.includes(extension)) {
      return false;
    }
    
    // Check if it's in allowed types
    return [...Object.values(ALLOWED_FILE_TYPES).flat()].includes(extension);
  };

  const getFileTypeIcon = (filename, isFolder = false) => {
    if (isFolder) return FILE_TYPE_ICONS.folder;
    if (!filename) return FILE_TYPE_ICONS.default;
    const extension = filename.toLowerCase().substring(filename.lastIndexOf('.'));
    return FILE_TYPE_ICONS[extension] || FILE_TYPE_ICONS.default;
  };

  const validateSelectedFiles = () => {
    const errors = [];
    const selectedFiles = Array.from(selectedSharePointFiles);
    
    logger.log('[SELECTION FILTER] Starting validation');
    logger.log('[SELECTION FILTER] Selected file IDs:', selectedFiles);
    logger.log('[SELECTION FILTER] Selected folder paths:', Array.from(selectedSharePointFolders));
    
    // FLEXIBLE MODE: Allow generation with or without selection
    if (selectedFiles.length === 0 && selectedSharePointFolders.size === 0) {
      console.warn('[SELECTION FILTER] ⚠️ No selection made - will use ALL available files');
      // Don't fail validation - just log the fallback behavior
    }

    // Check if any selected files are invalid
    let validCount = 0;
    let invalidCount = 0;
    selectedFiles.forEach(fileId => {
      const allFiles = flattenFileTree(sharePointFolderTree);
      const file = allFiles.find(f => f.id === fileId);
      if (file && isValidFileType(file.name)) {
        validCount++;
        logger.log(`[SELECTION FILTER] ✓ Valid file: ${file.name} (${fileId})`);
      } else if (file) {
        invalidCount++;
        logger.log(`[SELECTION FILTER] ✗ Invalid file type: ${file.name}`);
      }
    });

    // Count valid files in selected folders (including subfolders)
    selectedSharePointFolders.forEach(folderPath => {
      const files = sharePointFileCache[folderPath] || [];
      const validFilesInFolder = files.filter(f => !f.isFolder && isValidFileType(f.name));
      const invalidFilesInFolder = files.filter(f => !f.isFolder && !isValidFileType(f.name));
      validCount += validFilesInFolder.length;
      invalidCount += invalidFilesInFolder.length;
      logger.log(`[SELECTION FILTER] Folder "${folderPath}": ${validFilesInFolder.length} valid, ${invalidFilesInFolder.length} invalid`);
    });

    logger.log(`[SELECTION FILTER] Total valid files: ${validCount}`);
    logger.log(`[SELECTION FILTER] Total invalid files: ${invalidCount}`);

    if (validCount === 0) {
      errors.push("⚠️ STRICT FILTER: No valid files in selection. Please select files with supported formats (.docx, .pdf, .xlsx, .csv, .json, .xml, .txt)");
      if (invalidCount > 0) {
        errors.push(`${invalidCount} file(s) excluded due to unsupported format`);
      }
      console.error('[SELECTION FILTER] ❌ VALIDATION FAILED: No valid files');
    }

    setValidationErrors(errors);
    const isValid = errors.length === 0;
    logger.log(`[SELECTION FILTER] Validation result: ${isValid ? '✅ PASS' : '❌ FAIL'}`);
    return isValid;
  };

  // Fetch SharePoint folder hierarchy with lazy loading
  const fetchSharePointFolderHierarchy = async (folderPath = "") => {
    try {
      setLoadingFolders(prev => new Set(prev).add(folderPath));
      
      const response = await fetch("http://localhost:5000/api/sharepoint/folders", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ folder_path: folderPath })
      });

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }

      const result = await response.json();
      
      if (result.success) {
        const items = result.items || [];
        
        // Cache the fetched items
        setSharePointFileCache(prev => ({
          ...prev,
          [folderPath]: items
        }));

        // If root level, set the tree
        if (folderPath === "" || folderPath === "/") {
          setSharePointFolderTree(items);
        } else {
          // Update the tree with fetched items for this folder
          updateFolderInTree(folderPath, items);
        }
        
        // Clear any previous errors for this folder
        setValidationErrors(prev => prev.filter(err => !err.includes(`Failed to load folder`)));
      } else {
        const errorMsg = result.message || 'Unknown error';
        console.error("Failed to fetch folders:", errorMsg);
        setValidationErrors(prev => [...prev, `Failed to load folder: ${folderPath || 'root'} - ${errorMsg}`]);
      }
    } catch (error) {
      console.error("Error fetching folder hierarchy:", error);
      setValidationErrors(prev => [...prev, `Failed to load folder: ${folderPath || 'root'}`]);
    } finally {
      setLoadingFolders(prev => {
        const next = new Set(prev);
        next.delete(folderPath);
        return next;
      });
    }
  };

  // Update folder tree with children
  const updateFolderInTree = (folderPath, items) => {
    const updateTree = (nodes) => {
      return nodes.map(node => {
        if (node.path === folderPath) {
          return { ...node, children: items };
        }
        if (node.children) {
          return { ...node, children: updateTree(node.children) };
        }
        return node;
      });
    };
    
    setSharePointFolderTree(prev => updateTree(prev));
  };

  // Toggle folder expansion
  const toggleFolder = async (folderPath, hasChildren) => {
    const newExpanded = new Set(expandedFolders);
    
    if (newExpanded.has(folderPath)) {
      // Collapse
      newExpanded.delete(folderPath);
    } else {
      // Expand
      newExpanded.add(folderPath);
      
      // Fetch children if not already cached and has children
      if (hasChildren && !sharePointFileCache[folderPath]) {
        await fetchSharePointFolderHierarchy(folderPath);
      }
    }
    
    setExpandedFolders(newExpanded);
  };

  // Collapse all folders to show root view
  const collapseAllFolders = () => {
    setExpandedFolders(new Set());
    setValidationErrors([]);
  };

  // Select/deselect file
  const toggleFileSelection = (fileId, fileName = '') => {
    const newSelected = new Set(selectedSharePointFiles);
    const wasSelected = newSelected.has(fileId);
    
    if (wasSelected) {
      newSelected.delete(fileId);
      logger.log(`[FILE SELECTION] ❌ Deselected: ${fileName || fileId}`);
    } else {
      newSelected.add(fileId);
      logger.log(`[FILE SELECTION] ✅ Selected: ${fileName || fileId} (ID: ${fileId})`);
    }
    
    setSelectedSharePointFiles(newSelected);
    logger.log(`[FILE SELECTION] Total selected: ${newSelected.size} files`);
    setValidationErrors([]); // Clear errors when selection changes
  };

  // Select/deselect folder (selects all valid files within RECURSIVELY including subfolders)
  const toggleFolderSelection = (folderPath) => {
    const newSelectedFolders = new Set(selectedSharePointFolders);
    const newSelectedFiles = new Set(selectedSharePointFiles);
    
    logger.log(`[FOLDER SELECTION] Toggling folder: ${folderPath}`);
    
    // Recursive function to get all files from folder and its subfolders
    const getAllFilesRecursively = (path) => {
      const files = [];
      const folderContents = sharePointFileCache[path] || [];
      
      folderContents.forEach(item => {
        if (item.isFolder) {
          // Recursively get files from subfolder
          const subPath = item.path || `${path}/${item.name}`;
          files.push(...getAllFilesRecursively(subPath));
        } else if (isValidFileType(item.name)) {
          files.push(item);
        }
      });
      
      return files;
    };
    
    if (newSelectedFolders.has(folderPath)) {
      // DESELECT: Remove folder and ALL its files (including subfolders)
      newSelectedFolders.delete(folderPath);
      logger.log(`[FOLDER SELECTION] ❌ Deselecting folder: ${folderPath}`);
      
      const allFiles = getAllFilesRecursively(folderPath);
      allFiles.forEach(file => {
        newSelectedFiles.delete(file.id);
        logger.log(`[FOLDER SELECTION]    ❌ Removed file: ${file.name}`);
      });
      
      logger.log(`[FOLDER SELECTION] Removed ${allFiles.length} files from folder`);
    } else {
      // SELECT: Add folder and ALL its valid files (including subfolders)
      newSelectedFolders.add(folderPath);
      logger.log(`[FOLDER SELECTION] ✅ Selecting folder: ${folderPath}`);
      
      const allFiles = getAllFilesRecursively(folderPath);
      allFiles.forEach(file => {
        newSelectedFiles.add(file.id);
        logger.log(`[FOLDER SELECTION]    ✅ Added file: ${file.name} (${file.id})`);
      });
      
      logger.log(`[FOLDER SELECTION] Added ${allFiles.length} files from folder and subfolders`);
    }
    
    setSelectedSharePointFolders(newSelectedFolders);
    setSelectedSharePointFiles(newSelectedFiles);
    setValidationErrors([]);
  };

  // Flatten tree to get all files
  const flattenFileTree = (nodes) => {
    let files = [];
    nodes.forEach(node => {
      if (!node.isFolder) {
        files.push(node);
      }
      if (node.children) {
        files = files.concat(flattenFileTree(node.children));
      }
    });
    return files;
  };

  // Get selected files with validation - STRICT FILTER: Only explicitly selected nodes
  const getValidatedSelectedFiles = () => {
    logger.log('[STRICT FILTER] Building final file list from selection');
    const allFiles = flattenFileTree(sharePointFolderTree);
    const validFiles = [];
    const processedIds = new Set(); // Prevent duplicates
    const staleIds = []; // Track IDs that don't exist anymore
    
    logger.log('[STRICT FILTER] Total files in current tree:', allFiles.length);
    logger.log('[STRICT FILTER] Selected file IDs count:', selectedSharePointFiles.size);
    
    logger.log('[STRICT FILTER] Processing individually selected files...');
    // Add individually selected files ONLY
    selectedSharePointFiles.forEach(fileId => {
      const file = allFiles.find(f => f.id === fileId);
      if (file && isValidFileType(file.name) && !processedIds.has(file.id)) {
        validFiles.push(file);
        processedIds.add(file.id);
        logger.log(`[STRICT FILTER] ✓ Added file: ${file.name} (ID: ${file.id})`);
      } else if (file && !isValidFileType(file.name)) {
        logger.log(`[STRICT FILTER] ✗ Excluded (invalid type): ${file.name}`);
      } else if (!file) {
        logger.log(`[STRICT FILTER] ⚠️ Stale ID (not in current tree): ${fileId}`);
        staleIds.push(fileId);
      }
    });
    
    // Auto-remove stale IDs from selection
    if (staleIds.length > 0) {
      logger.log(`[STRICT FILTER] ⚠️ Removing ${staleIds.length} stale file IDs from selection`);
      const newSelectedFiles = new Set(selectedSharePointFiles);
      staleIds.forEach(id => newSelectedFiles.delete(id));
      setSelectedSharePointFiles(newSelectedFiles);
    }

    logger.log('[STRICT FILTER] Processing selected folders...');
    // Add files from selected folders ONLY (not unselected subfolders)
    selectedSharePointFolders.forEach(folderPath => {
      const folderFiles = sharePointFileCache[folderPath] || [];
      logger.log(`[STRICT FILTER] Folder "${folderPath}" contains ${folderFiles.length} items`);
      
      folderFiles.forEach(file => {
        if (!file.isFolder && isValidFileType(file.name) && !processedIds.has(file.id)) {
          validFiles.push(file);
          processedIds.add(file.id);
          logger.log(`[STRICT FILTER] ✓ Added from folder: ${file.name} (ID: ${file.id})`);
        } else if (file.isFolder) {
          logger.log(`[STRICT FILTER] ⊘ Skipped subfolder: ${file.name} (not explicitly selected)`);
        } else if (!isValidFileType(file.name)) {
          logger.log(`[STRICT FILTER] ✗ Excluded (invalid type): ${file.name}`);
        }
      });
    });

    logger.log(`[STRICT FILTER] ✅ Final filtered list: ${validFiles.length} files`);
    logger.log('[STRICT FILTER] File IDs:', validFiles.map(f => f.id));
    logger.log('[STRICT FILTER] File names:', validFiles.map(f => f.name));
    
    // HARD ENFORCEMENT: Return ONLY validated selected files, NO fallback to all files
    return validFiles;
  };

  // GitHub Configuration
  const configureGithub = async () => {
    setIsTestingConnection(true);
    setConnectionStatusMessage("Testing GitHub connection...");
    
    try {
      // First test the connection
      const testResponse = await fetch("http://localhost:5000/api/github/test-connection", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          username: githubUsername,
          token: githubToken,
          repo: githubRepo,
          branch: githubBranch || "main",
          path: githubPath,
          connection_name: "github"
        })
      });
      
      const testResult = await testResponse.json();
      
      if (testResult.status === "success" || testResult.status === "warning") {
        // Now configure/save the connection
        const configResponse = await fetch("http://localhost:5000/api/github/configure", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            username: githubUsername,
            token: githubToken,
            repo: githubRepo,
            branch: githubBranch || "main",
            path: githubPath,
            connection_name: "github"
          })
        });
        
        const configResult = await configResponse.json();
        
        if (configResult.status === "success") {
          setConfiguredSources(p => ({ ...p, github: true }));
          setConnectionStatusMessage(`✅ GitHub connected successfully! Repository: ${testResult.repo_name}`);
          
          // Update status immediately (no redundant status check needed)
          setSourceStatuses(prev => ({
            ...prev,
            github: { status: 'connected', message: '✅ Connected', timestamp: new Date() }
          }));
          
          // Fetch files immediately
          fetchSourceFiles("github");
          
          setTimeout(() => {
            setModal(null);
            setConnectionStatusMessage("");
          }, 2000);
        } else {
          setConnectionStatusMessage(`❌ Configuration failed: ${configResult.message || 'Unknown error'}`);
        }
      } else {
        // Show error message
        let errorMsg = `❌ ${testResult.message}`;
        if (testResult.fix_instructions && testResult.fix_instructions.length > 0) {
          errorMsg += "\n\n" + testResult.fix_instructions.slice(0, 3).join("\n");
        }
        setConnectionStatusMessage(errorMsg);
      }
      
      setIsTestingConnection(false);
    } catch (error) {
      setConnectionStatusMessage(`❌ Connection failed: ${error.message}`);
      setIsTestingConnection(false);
    }
  };

  // Azure DevOps Configuration
  const configureAzureDevOps = async () => {
    setIsTestingConnection(true);
    setConnectionStatus({ status: "testing", message: "Testing Azure DevOps connection..." });
    
    try {
      const requestBody = {
        organization: azureDevOpsOrg,
        token: azureDevOpsToken,
        project: azureDevOpsProject,
        connection_name: "azure"
      };

      const response = await fetch("http://localhost:5000/api/azure-devops/configure", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(requestBody)
      });

      const result = await response.json();
      
      if (result.status === "success") {
        setConfiguredSources(p => ({ ...p, azure: true }));
        setConnectionStatus({ status: "success", message: "Azure DevOps connected successfully!" });
        
        // Update status immediately
        setSourceStatuses(prev => ({
          ...prev,
          azure: { status: 'connected', message: '✅ Connected', timestamp: new Date() }
        }));
        
        // Fetch files immediately (no redundant status check)
        fetchSourceFiles("azure");
        
        setTimeout(() => setModal(null), 1500);
      } else {
        setConnectionStatus(result);
      }
      
      setIsTestingConnection(false);
    } catch (error) {
      setConnectionStatus({
        status: "error",
        message: "Connection failed",
        details: error.message || "Unable to reach backend server"
      });
      setIsTestingConnection(false);
    }
  };



  /* ═════════════════════════════════════════════════════════════════════════
     RENDER FUNCTIONS FOR EACH PAGE
  ═════════════════════════════════════════════════════════════════════════ */

  const renderDataSourcesPage = () => {
    const status = sourceStatuses[activeSource];
    const files = sourceFiles[activeSource] || [];
    const isConnected = status?.status === 'connected';
    const filteredFiles = files.filter(f => f.name.toLowerCase().includes(searchFiles.toLowerCase()));
    
    // Calculate selected count - include SharePoint hierarchical selection
    let selectedCount = activeSource === 'sharepoint' 
      ? selectedSharePointFiles.size
      : Object.values(selectedFiles).filter(Boolean).length;

    const handleSelectAll = () => {
      if (selectAllFiles) {
        setSelectedFiles({});
        setSelectAllFiles(false);
      } else {
        const all = {};
        filteredFiles.forEach(f => { all[f.id] = true; });
        setSelectedFiles(all);
        setSelectAllFiles(true);
      }
    };

    const toggleFile = (id) => {
      setSelectedFiles(p => {
        const next = { ...p, [id]: !p[id] };
        setSelectAllFiles(filteredFiles.every(f => next[f.id]));
        return next;
      });
    };

    return (
      <div style={{ display: "flex", gap: 20 }}>
        <div style={{ display: "flex", flexDirection: "column", gap: 20, width: 288, flexShrink: 0 }}>
          {/* Left Panel: Configure Sources */}
          <div style={{ background: "#FFFFFF", borderRadius: 16, padding: "24px 18px 28px", boxShadow: "0 2px 8px rgba(0,0,0,0.06), 0 1px 3px rgba(0,0,0,0.04)", border: "1px solid #E5E7EB" }}>
            <div style={{ display: "flex", alignItems: "center", gap: 9, marginBottom: 5 }}>
            <IconFolderOrange />
            <span style={{ fontWeight: 700, fontSize: 16, color: "#1a1a2e" }}>Configure Sources</span>
          </div>
          <p style={{ margin: "0 0 16px", fontSize: 12, color: "#718096" }}>Configure credentials to authenticate and load files</p>

          {SOURCES.map(src => {
            const isActive = activeSource === src.id;
            const status = sourceStatuses[src.id];
            const files = sourceFiles[src.id] || [];
            const isConnected = status?.status === 'connected';
            const isLoading = status?.status === 'loading';
            const isError = status?.status === 'error';
            
            return (
              <div key={src.id} onClick={() => { setActiveSource(src.id); setModal(src.id); }} style={{ position: "relative", display: "flex", alignItems: "center", justifyContent: "space-between", padding: "12px 14px", borderRadius: 10, marginBottom: 10, cursor: "pointer", border: isActive ? "2px solid #2563EB" : "1px solid #E5E7EB", background: isActive ? "linear-gradient(135deg, #EFF6FF 0%, #DBEAFE 100%)" : "#F9FAFB", transition: "all 0.2s cubic-bezier(0.4, 0, 0.2, 1)", boxShadow: isActive ? "0 0 0 3px rgba(37,99,235,0.1), 0 2px 6px rgba(0,0,0,0.04)" : "none" }}>
                {/* Accent bar for active state */}
                {isActive && (
                  <div style={{ position: "absolute", left: -1, top: 0, bottom: 0, width: 4, background: "linear-gradient(180deg, #2563EB 0%, #1E40AF 100%)", borderRadius: "4px 0 0 4px" }} />
                )}
                <div style={{ display: "flex", alignItems: "center", gap: 9 }}>
                  <src.Icon />
                  <div>
                    <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
                      <span style={{ fontWeight: 600, fontSize: 13, color: "#1a1a2e" }}>{src.name}</span>
                      {isConnected && files.length > 0 && (
                        <span style={{ fontSize: 10, fontWeight: 700, background: "#1d4ed8", color: "#ffffff", borderRadius: 10, padding: "1px 7px", letterSpacing: 0.2 }}>{files.length} files</span>
                      )}
                    </div>
                    <div style={{ fontSize: 11, color: isConnected ? "#16a34a" : "#a0aec0", marginTop: 1 }}>
                      {src.desc}
                    </div>
                  </div>
                </div>
                {isLoading ? (
                  <div style={{ display: "flex", alignItems: "center", gap: 5, padding: "4px 10px", borderRadius: 12, background: "#fef3c7", border: "1px solid #fbbf24", flexShrink: 0 }}>
                    <div style={{ width: 6, height: 6, borderRadius: "50%", background: "#f59e0b", animation: "pulse 1.5s ease-in-out infinite" }}></div>
                    <span style={{ fontSize: 11, fontWeight: 600, color: "#92400e" }}>Connecting...</span>
                  </div>
                ) : isConnected ? (
                  <div style={{ display: "flex", alignItems: "center", gap: 5, padding: "4px 10px", borderRadius: 12, background: "#d1fae5", border: "1px solid #6ee7b7", flexShrink: 0 }}>
                    <IcCheck />
                    <span style={{ fontSize: 11, fontWeight: 600, color: "#065f46" }}>Connected</span>
                  </div>
                ) : isError ? (
                  <div style={{ display: "flex", alignItems: "center", gap: 5, padding: "4px 10px", borderRadius: 12, background: "#fee2e2", border: "1px solid #fca5a5", flexShrink: 0 }}>
                    <span style={{ fontSize: 11, fontWeight: 600, color: "#dc2626" }}>⚠ Setup Required</span>
                  </div>
                ) : null}
              </div>
            );
          })}
        </div>

        {/* Chatbot Connection Section */}
        <div style={{ background: "#FFFFFF", borderRadius: 16, padding: "20px 18px 24px", boxShadow: "0 2px 8px rgba(0,0,0,0.06), 0 1px 3px rgba(0,0,0,0.04)", border: "1px solid #E5E7EB" }}>
          <div style={{ display: "flex", alignItems: "center", gap: 9, marginBottom: 5 }}>
            <div style={{ width: 32, height: 32, borderRadius: "50%", background: "linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%)", display: "flex", alignItems: "center", justifyContent: "center" }}>
              <IcBot />
            </div>
            <span style={{ fontWeight: 700, fontSize: 16, color: "#1a1a2e" }}>Chatbot Assistant</span>
          </div>
          <p style={{ margin: "0 0 16px", fontSize: 12, color: "#718096" }}>AI-powered verification and debugging support</p>

          <div style={{ marginBottom: 16, padding: "12px 14px", background: "#f9fafb", borderRadius: 8, border: "1px solid #e5e7eb" }}>
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 8 }}>
              <span style={{ fontSize: 11.5, fontWeight: 600, color: "#6b7280" }}>Connection Status</span>
              <div style={{ 
                padding: "3px 10px", 
                borderRadius: 4, 
                background: chatbotConnectionStatus === 'connected' ? '#d1fae5' : chatbotConnectionStatus === 'testing' ? '#fef3c7' : chatbotConnectionStatus === 'disconnected' ? '#fee2e2' : '#f3f4f6',
                border: `1px solid ${chatbotConnectionStatus === 'connected' ? '#6ee7b7' : chatbotConnectionStatus === 'testing' ? '#fbbf24' : chatbotConnectionStatus === 'disconnected' ? '#fca5a5' : '#d1d5db'}`,
                fontSize: 10.5,
                fontWeight: 700,
                color: chatbotConnectionStatus === 'connected' ? '#065f46' : chatbotConnectionStatus === 'testing' ? '#92400e' : chatbotConnectionStatus === 'disconnected' ? '#dc2626' : '#6b7280'
              }}>
                {chatbotConnectionStatus === 'connected' ? '✅ Connected' : chatbotConnectionStatus === 'testing' ? '⏳ Testing...' : chatbotConnectionStatus === 'disconnected' ? '❌ Disconnected' : '❓ Unknown'}
              </div>
            </div>
            <div style={{ fontSize: 11, color: "#9ca3af", lineHeight: 1.5 }}>
              {chatbotConnectionStatus === 'connected' ? `Connected to ${externalChatbotUrl}` : chatbotConnectionStatus === 'testing' ? 'Checking chatbot availability...' : 'Configure chatbot endpoint below'}
            </div>
          </div>

          {/* External Chatbot Configuration */}
          <div style={{ marginBottom: 16 }}>
            <div 
              onClick={() => setShowChatbotConfig(!showChatbotConfig)}
              style={{ 
                display: "flex", 
                alignItems: "center", 
                justifyContent: "space-between",
                padding: "8px 12px",
                background: "#f9fafb",
                borderRadius: 6,
                cursor: "pointer",
                border: "1px solid #e5e7eb"
              }}
            >
              <span style={{ fontSize: 12, fontWeight: 600, color: "#374151" }}>⚙️ Chatbot Settings</span>
              <span style={{ fontSize: 12, color: "#6b7280" }}>{showChatbotConfig ? '▼' : '▶'}</span>
            </div>
            
            {showChatbotConfig && (
              <div style={{ marginTop: 12, padding: "12px", background: "#f9fafb", borderRadius: 6, border: "1px solid #e5e7eb" }}>
                <label style={{ display: "block", fontSize: 11, fontWeight: 600, color: "#374151", marginBottom: 6 }}>
                  Chatbot API Endpoint
                </label>
                <input
                  type="text"
                  value={externalChatbotUrl}
                  onChange={(e) => setExternalChatbotUrl(e.target.value)}
                  placeholder="http://localhost:8000 or http://localhost:8001"
                  style={{
                    width: "100%",
                    padding: "8px 12px",
                    border: "1px solid #d1d5db",
                    borderRadius: 6,
                    fontSize: 12,
                    fontFamily: "'Courier New', monospace"
                  }}
                />
                <div style={{ marginTop: 8, fontSize: 10, color: "#6b7280", lineHeight: 1.4 }}>
                  💡 <strong>Quick URLs:</strong><br/>
                  • Main Backend: http://localhost:8000<br/>
                  • Standalone Chatbot: http://localhost:8001<br/>
                  • Custom External API: Your own endpoint
                </div>
              </div>
            )}
          </div>

          <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
            <button
              onClick={testChatbotConnection}
              disabled={chatbotConnectionStatus === 'testing'}
              style={{
                width: "100%",
                padding: "10px 16px",
                borderRadius: 8,
                border: "2px solid #0078d4",
                background: chatbotConnectionStatus === 'testing' ? '#f3f4f6' : '#ffffff',
                color: "#0078d4",
                fontWeight: 700,
                fontSize: 13,
                cursor: chatbotConnectionStatus === 'testing' ? 'not-allowed' : 'pointer',
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                gap: 8,
                opacity: chatbotConnectionStatus === 'testing' ? 0.6 : 1
              }}
            >
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
                <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>
              </svg>
              Test Connection
            </button>
            
            <button
              onClick={() => setActivePage("chatbot")}
              disabled={chatbotConnectionStatus !== 'connected'}
              style={{
                width: "100%",
                padding: "10px 16px",
                borderRadius: 8,
                border: "none",
                background: chatbotConnectionStatus === 'connected' ? 'linear-gradient(135deg, #0078d4 0%, #005a9e 100%)' : '#e5e7eb',
                color: chatbotConnectionStatus === 'connected' ? '#ffffff' : '#9ca3af',
                fontWeight: 700,
                fontSize: 13,
                cursor: chatbotConnectionStatus === 'connected' ? 'pointer' : 'not-allowed',
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                gap: 8,
                boxShadow: chatbotConnectionStatus === 'connected' ? '0 2px 8px rgba(0, 120, 212, 0.3)' : 'none'
              }}
            >
              🤖 Open Assistant
            </button>
          </div>

          <div style={{ marginTop: 12, padding: "10px 12px", background: "#eff6ff", borderRadius: 6, fontSize: 11, color: "#1e40af", lineHeight: 1.5 }}>
            <strong>💡 Tip:</strong> The assistant can explain test failures, suggest fixes, and provide debugging insights.
          </div>
        </div>
        </div>

        {/* Right Panel: File Browser */}
        <div style={{ flex: 1, background: "linear-gradient(135deg, #F8FAFC 0%, #EEF2FF 100%)", borderRadius: 16, padding: 20, boxShadow: "0 2px 8px rgba(0,0,0,0.06), 0 1px 3px rgba(0,0,0,0.04)", border: "1px solid #E5E7EB", display: "flex", flexDirection: "column", gap: 14 }}>
          <div style={{ background: "#FFFFFF", borderRadius: 12, overflow: "hidden", boxShadow: "0 2px 6px rgba(0,0,0,0.06), 0 1px 3px rgba(0,0,0,0.03)", border: "1px solid #E5E7EB", flex: 1, display: "flex", flexDirection: "column" }}>
            {(() => {
              const activeSourceObj = SOURCES.find(s => s.id === activeSource);
              const status = sourceStatuses[activeSource];
              const files = sourceFiles[activeSource] || [];
              const isConnected = status?.status === 'connected';
              const isLoading = status?.status === 'loading';
              
              return (
                <>
                  {/* Header */}
                  <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", padding: "14px 18px 12px", borderBottom: "1px solid #f0f2f5" }}>
                    <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                      {activeSourceObj && <activeSourceObj.Icon />}
                      <div>
                        <div style={{ fontWeight: 700, fontSize: 15, color: "#1a1a2e" }}>{activeSourceObj?.name || 'Source'}</div>
                        <div style={{ fontSize: 11.5, color: "#9ca3af", marginTop: 1 }}>
                          {isConnected ? (
                            <>
                              {files.length} files • {selectedCount} selected
                              {activeSource === 'sharepoint' && selectedSharePointFiles.size > 0 && getValidatedSelectedFiles().length > 0 && (
                                <span style={{ marginLeft: 6, color: "#0078d4", fontWeight: 600 }}>
                                  ({getValidatedSelectedFiles().slice(0, 2).map(f => f.name).join(', ')}
                                  {getValidatedSelectedFiles().length > 2 && `, +${getValidatedSelectedFiles().length - 2} more`})
                                </span>
                              )}
                            </>
                          ) : status?.message || 'Not connected'}
                        </div>
                      </div>
                    </div>
                    {isConnected && files.length > 0 && (
                      <button onClick={handleSelectAll} style={{ padding: "6px 16px", borderRadius: 5, border: "none", cursor: "pointer", background: "#0078d4", color: "#ffffff", fontWeight: 600, fontSize: 12 }}>
                        {selectAllFiles ? "Deselect all" : "Select all"}
                      </button>
                    )}
                  </div>

            {/* Search */}
            <div style={{ padding: "14px 18px 12px" }}>
              <div style={{ position: "relative", display: "flex", alignItems: "center", gap: 10, border: "1.5px solid #E5E7EB", borderRadius: 10, padding: "10px 14px", background: "#F9FAFB", transition: "all 0.2s" }}>
                <IcSearch />
                <input type="text" placeholder="Search files..." value={searchFiles} onChange={e => setSearchFiles(e.target.value)} onFocus={(e) => { e.target.parentElement.style.borderColor = "#2563EB"; e.target.parentElement.style.background = "#FFFFFF"; e.target.parentElement.style.boxShadow = "0 0 0 3px rgba(37,99,235,0.1)"; }} onBlur={(e) => { e.target.parentElement.style.borderColor = "#E5E7EB"; e.target.parentElement.style.background = "#F9FAFB"; e.target.parentElement.style.boxShadow = "none"; }} style={{ border: "none", outline: "none", flex: 1, fontSize: 13, color: "#111827", fontFamily: "inherit", background: "transparent" }}/>
              </div>
            </div>

            {/* File List */}
            <div style={{ flex: 1, overflowY: "auto", padding: "0 4px 12px" }}>
              {isLoading ? (
                <div style={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", padding: "60px 20px", color: "#6b7280" }}>
                  <div style={{ width: 40, height: 40, border: "3px solid #e5e7eb", borderTop: "3px solid #3b82f6", borderRadius: "50%", animation: "spin 1s linear infinite", marginBottom: 16 }}></div>
                  <p style={{ fontSize: 14, fontWeight: 600, margin: 0 }}>Checking connection...</p>
                  <p style={{ fontSize: 12, color: "#9ca3af", margin: "8px 0 0" }}>Please wait</p>
                </div>
              ) : !isConnected || !configuredSources[activeSource] ? (
                <div style={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", padding: "80px 40px", color: "#6B7280", textAlign: "center" }}>
                  {/* Icon */}
                  <div style={{ width: 80, height: 80, borderRadius: "50%", background: "linear-gradient(135deg, #EFF6FF 0%, #DBEAFE 100%)", display: "flex", alignItems: "center", justifyContent: "center", marginBottom: 20, boxShadow: "0 4px 12px rgba(37,99,235,0.15)" }}>
                    <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#2563EB" strokeWidth="2">
                      <path d="M12 22C6.477 22 2 17.523 2 12S6.477 2 12 2s10 4.477 10 10-4.477 10-10 10z"/>
                      <path d="M8 12h8M12 8v8"/>
                    </svg>
                  </div>
                  
                  {/* Title */}
                  <p style={{ fontSize: 17, fontWeight: 700, margin: 0, color: "#111827", letterSpacing: "-0.3px" }}>🔌 Connect Your Source</p>
                  
                  {/* Description */}
                  <p style={{ fontSize: 13, color: "#6B7280", margin: "10px 0 24px", maxWidth: 320, lineHeight: 1.6 }}>
                    Securely connect {activeSourceObj?.name || 'this source'} to start browsing files and generating test cases.
                  </p>
                  
                  {/* CTA Button */}
                  <button onClick={() => setModal(activeSource)} className="hoverable-card" style={{ padding: "12px 24px", borderRadius: 10, border: "none", cursor: "pointer", background: "linear-gradient(135deg, #2563EB 0%, #1E40AF 100%)", color: "#FFFFFF", fontWeight: 700, fontSize: 13.5, boxShadow: "0 4px 12px rgba(37,99,235,0.25)", display: "flex", alignItems: "center", gap: 8 }}>
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
                      <path d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z"/>
                      <circle cx="12" cy="12" r="3"/>
                    </svg>
                    Configure Source
                  </button>
                </div>
              ) : files.length === 0 && activeSource !== 'sharepoint' ? (
                <div style={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", padding: "60px 20px", color: "#6b7280" }}>
                  <svg width="64" height="64" viewBox="0 0 24 24" fill="none" style={{ marginBottom: 16, opacity: 0.4 }}>
                    <path d="M13 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V9l-7-7z" stroke="currentColor" strokeWidth="2" fill="none"/>
                    <path d="M13 2v7h7" stroke="currentColor" strokeWidth="2" fill="none"/>
                  </svg>
                  <p style={{ fontSize: 14, fontWeight: 600, margin: 0 }}>No files available</p>
                  <p style={{ fontSize: 12, color: "#9ca3af", margin: "8px 0 0" }}>This source has no files to display</p>
                </div>
              ) : activeSource === 'sharepoint' ? (
                // SharePoint Hierarchical Folder View
                <div style={{ padding: "8px 14px" }}>
                  {/* View Mode Toggle */}
                  <div style={{ display: "flex", gap: 6, marginBottom: 12 }}>
                    <div style={{ flex: 1, display: "flex", gap: 6, padding: "4px", background: "#f9fafb", borderRadius: 6 }}>
                      <button 
                        onClick={() => setSharePointViewMode("hierarchy")}
                        style={{ 
                          flex: 1, padding: "6px 12px", borderRadius: 4, border: "none",
                          background: sharePointViewMode === "hierarchy" ? "#ffffff" : "transparent",
                          color: sharePointViewMode === "hierarchy" ? "#0078d4" : "#6b7280",
                          fontWeight: 600, fontSize: 11, cursor: "pointer",
                          boxShadow: sharePointViewMode === "hierarchy" ? "0 1px 2px rgba(0,0,0,0.05)" : "none"
                        }}>
                        📂 Folder Hierarchy
                      </button>
                      <button 
                        onClick={() => setSharePointViewMode("flat")}
                        style={{ 
                          flex: 1, padding: "6px 12px", borderRadius: 4, border: "none",
                          background: sharePointViewMode === "flat" ? "#ffffff" : "transparent",
                          color: sharePointViewMode === "flat" ? "#0078d4" : "#6b7280",
                          fontWeight: 600, fontSize: 11, cursor: "pointer",
                          boxShadow: sharePointViewMode === "flat" ? "0 1px 2px rgba(0,0,0,0.05)" : "none"
                        }}>
                        📋 Flat List
                      </button>
                    </div>
                    {sharePointViewMode === "hierarchy" && expandedFolders.size > 0 && (
                      <button
                        onClick={collapseAllFolders}
                        style={{
                          padding: "6px 14px",
                          borderRadius: 6,
                          border: "1px solid #d1d5db",
                          background: "#ffffff",
                          color: "#6b7280",
                          fontSize: 11,
                          fontWeight: 600,
                          cursor: "pointer",
                          whiteSpace: "nowrap",
                          transition: "all 0.2s"
                        }}
                        onMouseOver={(e) => { e.currentTarget.style.background = "#f3f4f6"; e.currentTarget.style.borderColor = "#9ca3af"; }}
                        onMouseOut={(e) => { e.currentTarget.style.background = "#ffffff"; e.currentTarget.style.borderColor = "#d1d5db"; }}
                        title="Collapse all folders and return to root view"
                      >
                        ⬅️ Collapse All
                      </button>
                    )}
                  </div>

                  {/* File Type Filter Info */}
                  <div style={{ padding: "10px 12px", background: "#eff6ff", border: "1px solid #bfdbfe", borderRadius: 6, marginBottom: 12 }}>
                    <div style={{ fontSize: 11, fontWeight: 700, color: "#1e40af", marginBottom: 4 }}>
                      ✓ Allowed File Types
                    </div>
                    <div style={{ fontSize: 10.5, color: "#1e40af", lineHeight: 1.6 }}>
                      Documents: .docx, .pdf, .txt, .md • Spreadsheets: .xlsx, .csv • Data: .json, .xml
                    </div>
                  </div>

                  {/* Validation Errors */}
                  {validationErrors.length > 0 && (
                    <div style={{ padding: "10px 12px", background: "#fee2e2", border: "1px solid #fca5a5", borderRadius: 6, marginBottom: 12 }}>
                      {validationErrors.map((error, idx) => (
                        <div key={idx} style={{ fontSize: 11.5, fontWeight: 600, color: "#991b1b", marginBottom: idx < validationErrors.length - 1 ? 4 : 0 }}>
                          ⚠️ {error}
                        </div>
                      ))}
                    </div>
                  )}

                  {sharePointViewMode === "hierarchy" ? (
                    // Hierarchical Folder Tree
                    <div style={{ fontSize: 12 }}>
                      {sharePointFolderTree.length === 0 ? (
                        <div style={{ textAlign: "center", padding: "40px 20px", color: "#9ca3af" }}>
                          <svg width="48" height="48" viewBox="0 0 24 24" fill="none" style={{ margin: "0 auto 12px", opacity: 0.4 }}>
                            <path d="M3 7v10a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2h-6l-2-2H5a2 2 0 00-2 2z" stroke="currentColor" strokeWidth="2"/>
                          </svg>
                          <p style={{ margin: 0, fontSize: 13, fontWeight: 600 }}>Loading folders...</p>
                          <p style={{ margin: "6px 0 0", fontSize: 11 }}>Please wait while we fetch the folder structure</p>
                        </div>
                      ) : (
                        <div>
                          {(() => {
                            // Filter folder tree based on search
                            const filterFolderTree = (nodes, searchTerm) => {
                              if (!searchTerm) return nodes;
                              
                              return nodes.reduce((acc, node) => {
                                const isFolder = node.isFolder || node.type === 'folder';
                                const matchesSearch = node.name.toLowerCase().includes(searchTerm.toLowerCase());
                                
                                if (isFolder) {
                                  // For folders, recursively filter children
                                  const filteredChildren = node.children ? filterFolderTree(node.children, searchTerm) : [];
                                  // Include folder if it has matching children or if folder name matches
                                  if (filteredChildren.length > 0 || matchesSearch) {
                                    acc.push({
                                      ...node,
                                      children: filteredChildren
                                    });
                                  }
                                } else {
                                  // For files, include if name matches
                                  if (matchesSearch) {
                                    acc.push(node);
                                  }
                                }
                                
                                return acc;
                              }, []);
                            };
                            
                            const renderFolderTree = (nodes, level = 0) => {
                              return nodes.map((node, idx) => {
                                const isFolder = node.isFolder || node.type === 'folder';
                                const isExpanded = expandedFolders.has(node.path);
                                const isLoading = loadingFolders.has(node.path);
                                const isFileSelected = selectedSharePointFiles.has(node.id);
                                const isFolderSelected = selectedSharePointFolders.has(node.path);
                                const isValidFile = !isFolder && isValidFileType(node.name);
                                const fileIcon = getFileTypeIcon(node.name, isFolder);
                                const hasChildren = node.hasChildren || (node.children && node.children.length > 0);
                                
                                return (
                                  <div key={node.id || node.path || idx}>
                                    <div 
                                      style={{ 
                                        display: "flex", 
                                        alignItems: "center", 
                                        padding: node.size ? "8px 10px":"6px 10px", 
                                        marginLeft: `${level * 20}px`,
                                        borderRadius: 5,
                                        background: (isFileSelected || isFolderSelected) ? "#eff6ff" : "transparent",
                                        cursor: "pointer",
                                        transition: "background 0.15s",
                                        border: (isFileSelected || isFolderSelected) ? "1px solid #bfdbfe" : "1px solid transparent"
                                      }}
                                      onMouseEnter={(e) => { if (!isFileSelected && !isFolderSelected) e.currentTarget.style.background = "#f9fafb"; }}
                                      onMouseLeave={(e) => { if (!isFileSelected && !isFolderSelected) e.currentTarget.style.background = "transparent"; }}
                                    >
                                      {isFolder && (
                                        <div 
                                          onClick={() => toggleFolder(node.path, hasChildren)}
                                          style={{ 
                                            width: 16, 
                                            height: 16, 
                                            display: "flex", 
                                            alignItems: "center", 
                                            justifyContent: "center",
                                            marginRight: 6,
                                            cursor: "pointer"
                                          }}
                                        >
                                          {isLoading ? (
                                            <div style={{ width: 10, height: 10, border: "2px solid #e5e7eb", borderTop: "2px solid #3b82f6", borderRadius: "50%", animation: "spin 1s linear infinite" }}></div>
                                          ) : hasChildren ? (
                                            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" style={{ transform: isExpanded ? "rotate(90deg)" : "rotate(0deg)", transition: "transform 0.2s" }}>
                                              <path d="M9 18l6-6-6-6" stroke="#6b7280" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                                            </svg>
                                          ) : (
                                            <div style={{ width: 12 }}></div>
                                          )}
                                        </div>
                                      )}
                                      
                                      {!isFolder && <div style={{ width: 16, marginRight: 6 }}></div>}
                                      
                                      <div
                                        onClick={ () => isFolder ? toggleFolderSelection(node.path) : toggleFileSelection(node.id, node.name)}
                                        style={{ 
                                          width: 16, 
                                          height: 16, 
                                          border: `2px solid ${(isFileSelected || isFolderSelected) ? "#0078d4" : "#d1d5db"}`,
                                          borderRadius: 3,
                                          background: (isFileSelected || isFolderSelected) ? "#0078d4" : "#ffffff",
                                          display: "flex",
                                          alignItems: "center",
                                          justifyContent: "center",
                                          marginRight: 8,
                                          cursor: "pointer",
                                          flexShrink: 0
                                        }}
                                      >
                                        {(isFileSelected || isFolderSelected) && (
                                          <svg width="10" height="10" viewBox="0 0 24 24" fill="none">
                                            <path d="M20 6L9 17l-5-5" stroke="#ffffff" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"/>
                                          </svg>
                                        )}
                                      </div>
                                      
                                      <span style={{ marginRight: 8, fontSize: 16 }}>{fileIcon}</span>
                                      
                                      <div style={{ flex: 1, minWidth: 0 }}>
                                        <div style={{ 
                                          fontSize: 12, 
                                          fontWeight: isFolder ? 600 : 500, 
                                          color: isFolder ? "#1a1a2e" : (isValidFile ? "#374151" : "#9ca3af"),
                                          whiteSpace: "nowrap",
                                          overflow: "hidden",
                                          textOverflow: "ellipsis"
                                        }}>
                                          {node.name}
                                          {!isFolder && !isValidFile && (
                                            <span style={{ marginLeft: 6, fontSize: 9, color: "#dc2626", fontWeight: 600 }}>
                                              (EXCLUDED)
                                            </span>
                                          )}
                                        </div>
                                        {node.size && (
                                          <div style={{ fontSize: 10, color: "#9ca3af", marginTop: 2 }}>
                                            {node.size} • {node.last_modified || node.lastModified}
                                          </div>
                                        )}
                                      </div>
                                    </div>
                                    
                                    {isFolder && isExpanded && node.children && node.children.length > 0 && (
                                      <div>
                                        {renderFolderTree(node.children, level + 1)}
                                      </div>
                                    )}
                                  </div>
                                );
                              });
                            };
                            
                            // Apply search filter to folder tree
                            const filteredTree = filterFolderTree(sharePointFolderTree, searchFiles);
                            return renderFolderTree(filteredTree);
                          })()}
                        </div>
                      )}
                    </div>
                  ) : (
                    // Flat File List View (existing functionality)
                    files.filter(f => f.name.toLowerCase().includes(searchFiles.toLowerCase())).map((file, idx, arr) => {
                  const isSel = !!selectedFiles[file.id];
                  const isLast = idx === arr.length - 1;
                  const badge = file.badge ? BADGE_STYLES[file.badge] : null;
                  return (
                    <div key={file.id} onClick={() => toggleFile(file.id)} style={{ display: "flex", alignItems: "center", gap: 12, padding: "12px 18px", borderBottom: isLast ? "none" : "1px solid #f5f7fa", cursor: "pointer", background: isSel ? "#f0f9ff" : "#ffffff", transition: "background 0.1s" }}>
                      <div style={{ width: 16, height: 16, borderRadius: 4, flexShrink: 0, border: `1.5px solid ${isSel ? "#0078d4" : "#d1d5db"}`, background: isSel ? "#0078d4" : "#ffffff", display: "flex", alignItems: "center", justifyContent: "center" }}>
                        {isSel && <svg width="9" height="9" viewBox="0 0 12 12" fill="none" stroke="#fff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><polyline points="1.5,6 4.5,9 10.5,3"/></svg>}
                      </div>
                      <div style={{ flex: 1, minWidth: 0 }}>
                        <div style={{ display: "flex", alignItems: "center", gap: 7, flexWrap: "wrap" }}>
                          <span style={{ fontWeight: 600, fontSize: 13, color: "#1a1a2e", whiteSpace: "nowrap" }}>{file.name}</span>
                          {badge && <span style={{ fontSize: 10, fontWeight: 700, background: badge.bg, color: badge.color, border: `1px solid ${badge.border}`, borderRadius: 4, padding: "1px 7px", letterSpacing: 0.4, textTransform: "uppercase" }}>{file.badge}</span>}
                        </div>
                        <div style={{ fontSize: 11, color: "#9ca3af", marginTop: 3, display: "flex", alignItems: "center", gap: 6 }}>
                          <span>{file.type}</span><span style={{ color: "#d1d5db" }}>•</span><span>{file.size}</span><span style={{ color: "#d1d5db" }}>•</span><span>{file.last_modified}</span>
                        </div>
                      </div>
                    </div>
                  );
                })
                  )}
                </div>
              ) : (
                files.filter(f => f.name.toLowerCase().includes(searchFiles.toLowerCase())).map((file, idx, arr) => {
                  const isSel = !!selectedFiles[file.id];
                  const isLast = idx === arr.length - 1;
                  const badge = file.badge ? BADGE_STYLES[file.badge] : null;
                  return (
                    <div key={file.id} onClick={() => toggleFile(file.id)} style={{ display: "flex", alignItems: "center", gap: 12, padding: "12px 18px", borderBottom: isLast ? "none" : "1px solid #f5f7fa", cursor: "pointer", background: isSel ? "#f0f9ff" : "#ffffff", transition: "background 0.1s" }}>
                      <div style={{ width: 16, height: 16, borderRadius: 4, flexShrink: 0, border: `1.5px solid ${isSel ? "#0078d4" : "#d1d5db"}`, background: isSel ? "#0078d4" : "#ffffff", display: "flex", alignItems: "center", justifyContent: "center" }}>
                        {isSel && <svg width="9" height="9" viewBox="0 0 12 12" fill="none" stroke="#fff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><polyline points="1.5,6 4.5,9 10.5,3"/></svg>}
                      </div>
                      <div style={{ flex: 1, minWidth: 0 }}>
                        <div style={{ display: "flex", alignItems: "center", gap: 7, flexWrap: "wrap" }}>
                          <span style={{ fontWeight: 600, fontSize: 13, color: "#1a1a2e", whiteSpace: "nowrap" }}>{file.name}</span>
                          {badge && <span style={{ fontSize: 10, fontWeight: 700, background: badge.bg, color: badge.color, border: `1px solid ${badge.border}`, borderRadius: 4, padding: "1px 7px", letterSpacing: 0.4, textTransform: "uppercase" }}>{file.badge}</span>}
                        </div>
                        <div style={{ fontSize: 11, color: "#9ca3af", marginTop: 3, display: "flex", alignItems: "center", gap: 6 }}>
                          <span>{file.type}</span><span style={{ color: "#d1d5db" }}>•</span><span>{file.size}</span><span style={{ color: "#d1d5db" }}>•</span><span>{file.last_modified}</span>
                        </div>
                      </div>
                    </div>
                  );
                })
              )}
            </div>
                </>
              );
            })()}
          </div>

          {/* Bottom Action Bar */}
          {selectedCount > 0 && (
            <div style={{ background: "#ffffff", borderRadius: 8, padding: "12px 18px", display: "flex", alignItems: "center", justifyContent: "space-between", boxShadow: "0 1px 3px rgba(0,0,0,0.06)" }}>
              <span style={{ fontSize: 13, color: "#4b5563", fontWeight: 500 }}>{selectedCount} file{selectedCount > 1 ? "s" : ""} selected</span>
              <div style={{ display: "flex", gap: 8 }}>
                {activeSource === 'sharepoint' && (
                  <button onClick={clearSharePointSelections} style={{ padding: "8px 16px", borderRadius: 6, border: "1px solid #d1d5db", cursor: "pointer", background: "#ffffff", color: "#4b5563", fontWeight: 600, fontSize: 12 }}>🗑️ Clear</button>
                )}
                <button onClick={() => setActivePage("test-type")} style={{ padding: "10px 24px", borderRadius: 8, border: "none", cursor: "pointer", background: "linear-gradient(135deg, #2563EB 0%, #1E40AF 100%)", color: "#ffffff", fontWeight: 700, fontSize: 13, boxShadow: "0 4px 12px rgba(37,99,235,0.25)" }}>Use Selected Files →</button>
              </div>
            </div>
          )}
        </div>
      </div>
    );
  };

  const renderTestTypePage = () => (
    <div style={{ background: "#FFFFFF", borderRadius: 16, padding: "24px 26px 32px", boxShadow: "0 2px 8px rgba(0,0,0,0.06), 0 1px 3px rgba(0,0,0,0.04)", border: "1px solid #E5E7EB", minHeight: "calc(100% - 0px)" }}>
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 6 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
            <circle cx="12" cy="12" r="10" stroke="#3b82f6" strokeWidth="2"/>
            <circle cx="12" cy="12" r="5" fill="#3b82f6"/>
          </svg>
          <h2 style={{ margin: 0, fontSize: 18, fontWeight: 700, color: "#1a1a2e" }}>Select Test Types</h2>
        </div>
        <div style={{ display: "flex", gap: 8 }}>
          <button
            onClick={selectAllTestTypes}
            style={{
              padding: "7px 14px",
              borderRadius: 6,
              border: "1px solid #3b82f6",
              background: "#ffffff",
              color: "#3b82f6",
              fontSize: 12,
              fontWeight: 600,
              cursor: "pointer",
              transition: "all 0.2s"
            }}
            onMouseOver={(e) => { e.currentTarget.style.background = "#dbeafe"; }}
            onMouseOut={(e) => { e.currentTarget.style.background = "#ffffff"; }}
          >
            Select All
          </button>
          <button
            onClick={clearTestTypeSelection}
            style={{
              padding: "7px 14px",
              borderRadius: 6,
              border: "1px solid #d1d5db",
              background: "#ffffff",
              color: "#6b7280",
              fontSize: 12,
              fontWeight: 600,
              cursor: "pointer",
              transition: "all 0.2s"
            }}
            onMouseOver={(e) => { e.currentTarget.style.background = "#f3f4f6"; }}
            onMouseOut={(e) => { e.currentTarget.style.background = "#ffffff"; }}
          >
            Clear
          </button>
        </div>
      </div>
      <p style={{ margin: "0 0 20px", fontSize: 12.5, color: "#718096" }}>
        Choose comprehensive test categories covering all aspects of RAG validation
      </p>

      <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 10 }}>
        {TEST_TYPES.map(({ id, name, desc, checks }) => {
          const sel = selectedTestTypes.includes(id);
          return (
            <div key={id} style={{ padding: "14px 14px 12px", border: `1px solid ${sel ? "#bfdbfe" : "#e8ecf0"}`, borderRadius: 8, background: "#ffffff", boxShadow: sel ? "0 0 0 2px #dbeafe" : "none", display: "flex", flexDirection: "column" }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", marginBottom: 8 }}>
                <div style={{ width: 18, height: 18, borderRadius: "50%", background: "#f3f4f6", display: "flex", alignItems: "center", justifyContent: "center" }}>
                  <div style={{ width: 8, height: 8, borderRadius: "50%", background: "#9ca3af" }}/>
                </div>
                <div onClick={() => toggleTestType(id)} style={{ width: 16, height: 16, borderRadius: "50%", border: `2px solid ${sel ? "#3b82f6" : "#d1d5db"}`, background: sel ? "#3b82f6" : "#ffffff", display: "flex", alignItems: "center", justifyContent: "center", cursor: "pointer" }}>
                  {sel && <div style={{ width: 6, height: 6, borderRadius: "50%", background: "#ffffff" }}/>}
                </div>
              </div>
              <div onClick={() => toggleTestType(id)} style={{ fontWeight: 700, fontSize: 12.5, color: "#111827", lineHeight: 1.35, marginBottom: 5, cursor: "pointer" }}>{name}</div>
              <div onClick={() => toggleTestType(id)} style={{ fontSize: 11, color: "#9ca3af", lineHeight: 1.5, marginBottom: 10, flex: 1, cursor: "pointer" }}>{desc}</div>
              <div onClick={(e) => { e.stopPropagation(); setChecklistModal(id); }} style={{ fontSize: 11.5, color: "#3b82f6", fontWeight: 600, cursor: "pointer", display: "flex", alignItems: "center", gap: 4, transition: "color 0.2s" }}>
                <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="#3b82f6" strokeWidth="2.5" strokeLinecap="round">
                  <line x1="12" y1="5" x2="12" y2="19"/>
                  <line x1="5" y1="12" x2="19" y2="12"/>
                </svg>
                {checks} validation checks
                <svg width="9" height="9" viewBox="0 0 24 24" fill="none" stroke="#3b82f6" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                  <polygon points="5,3 19,12 5,21"/>
                </svg>
              </div>
            </div>
          );
        })}
      </div>

      {selectedTestTypes.length > 0 && (
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginTop: 22, paddingTop: 18, borderTop: "1px solid #e8ecf0" }}>
          <span style={{ fontSize: 13, color: "#6b7280" }}>
            {selectedTestTypes.length} test type{selectedTestTypes.length > 1 ? "s" : ""} selected
          </span>
          <button onClick={() => setActivePage("generate")} style={{ padding: "10px 24px", borderRadius: 8, border: "none", cursor: "pointer", background: "linear-gradient(135deg, #2563EB 0%, #1E40AF 100%)", color: "#ffffff", fontWeight: 700, fontSize: 13, boxShadow: "0 4px 12px rgba(37,99,235,0.25)" }}>
            Continue to Generate Tests →
          </button>
        </div>
      )}
    </div>
  );

  const renderGeneratePage = () => {
    const generateDetailedTests = () => {
      setIsGenerating(true);
      
      // Enhanced AI-guided test generation following comprehensive instructions
      setTimeout(() => {
        const detailed = [];
        let testCounter = 1;
        
        selectedTestTypes.forEach(testTypeId => {
          const testType = TEST_TYPES.find(t => t.id === testTypeId);
          const checklist = TEST_CHECKLISTS[testTypeId];
          
          if (testType && checklist) {
            checklist.forEach((checkItem, idx) => {
              // Determine priority based on test type context
              const getPriority = () => {
                if (checkItem.item.toLowerCase().includes('security') || 
                    checkItem.item.toLowerCase().includes('authentication') ||
                    checkItem.item.toLowerCase().includes('critical')) return 'High';
                if (checkItem.item.toLowerCase().includes('validation') ||
                    checkItem.item.toLowerCase().includes('accuracy')) return 'High';
                return 'Medium';
              };
              
              // Generate comprehensive test scenarios for each checklist item
              const scenarios = [
                // Positive Test Scenario
                {
                  id: `TC_${String(testCounter++).padStart(3, '0')}`,
                  category: testType.name,
                  checklistItem: checkItem.item,
                  testType: "Positive",
                  test_scenario: checkItem.item,  // 🔥 NEW: Test Scenario field
                  scenario: `${checkItem.item} - Happy Path Validation`,
                  description: checkItem.validation,  // 🔥 NEW: Test Case field
                  preconditions: `1. User authenticated and logged into the system\n2. RAG system is operational\n3. Required data sources are configured and accessible\n4. Test environment is stable`,
                  steps: `1. Set up test environment with valid configuration\n2. Configure data source with appropriate permissions\n3. ${checkItem.validation}\n4. Submit valid test query or input\n5. Capture system response\n6. Verify results against expected behavior\n7. Validate response formatting and completeness\n8. Document test outcome`,
                  sampleData: `Valid Query: "Retrieve documentation for [${testType.name}]"\nExpected Input: Well-formed query with proper context\nTest Data: Representative production-like data`,
                  expectedResult: `${checkItem.expected}\n✓ Response is accurate and complete\n✓ Response time is within acceptable limits\n✓ No errors or warnings in logs\n✓ ${checkItem.item} functions as designed`,
                  priority: getPriority(),
                  severity: 'Medium'
                },
                // Negative Test Scenario
                {
                  id: `TC_${String(testCounter++).padStart(3, '0')}`,
                  category: testType.name,
                  checklistItem: checkItem.item,
                  testType: "Negative",
                  test_scenario: `${checkItem.item} - Error Handling`,  // 🔥 NEW: Test Scenario field
                  scenario: `${checkItem.item} - Error Handling & Edge Cases`,
                  description: `Validate error handling for ${checkItem.validation.toLowerCase()}`,  // 🔥 NEW: Test Case field
                  preconditions: `1. User authenticated and logged into the system\n2. RAG system is operational\n3. Test environment configured for negative testing`,
                  steps: `1. Set up test environment with edge case scenarios\n2. Configure invalid or malformed input data\n3. ${checkItem.validation} with invalid parameters\n4. Submit test query with missing required fields\n5. Observe error handling mechanisms\n6. Verify appropriate error messages are displayed\n7. Validate system recovers gracefully\n8. Ensure no data corruption or system crashes`,
                  sampleData: `Invalid Queries:\n• Empty or null input\n• Malformed syntax\n• SQL injection attempts\n• Excessively long input (boundary testing)\n• Special characters: <script>, DROP TABLE, etc.`,
                  expectedResult: `System handles errors gracefully:\n✓ Appropriate error message displayed to user\n✓ Error logged for troubleshooting\n✓ System remains stable (no crashes)\n✓ Fallback behavior activated if applicable\n✓ Security measures prevent exploitation\n✓ User guidance provided for correction`,
                  priority: getPriority(),
                  severity: 'High'
                },
                // Edge Case / Boundary Test Scenario
                {
                  id: `TC_${String(testCounter++).padStart(3, '0')}`,
                  category: testType.name,
                  checklistItem: checkItem.item,
                  testType: "Edge Case",
                  test_scenario: `${checkItem.item} - Boundary Testing`,  // 🔥 NEW: Test Scenario field
                  scenario: `${checkItem.item} - Boundary & Edge Case Validation`,
                  description: `Validate ${checkItem.validation.toLowerCase()} under boundary conditions`,  // 🔥 NEW: Test Case field
                  preconditions: `1. System configured for boundary testing\n2. Edge case test data prepared\n3. Monitoring tools enabled`,
                  steps: `1. Identify boundary conditions for ${checkItem.item}\n2. Test with minimum acceptable values\n3. Test with maximum acceptable values\n4. Test with values just beyond boundaries\n5. ${checkItem.validation} with edge cases\n6. Monitor system behavior and performance\n7. Validate handling of special conditions\n8. Document boundary behavior`,
                  sampleData: `Boundary Test Cases:\n• Minimum input length (0 or 1 character)\n• Maximum input length (system limit)\n• Special characters and Unicode\n• Concurrent requests (load testing)\n• Large dataset processing\n• Empty result sets`,
                  expectedResult: `System handles boundaries correctly:\n✓ Minimum values processed without errors\n✓ Maximum values handled within limits\n✓ Appropriate warnings for boundary violations\n✓ Performance acceptable at scale\n✓ ${checkItem.expected} under all conditions`,
                  priority: 'Medium',
                  severity: 'Medium'
                }
              ];
              
              detailed.push(...scenarios);
            });
          }
        });
        
        setDetailedTestCases(detailed);
        setIsGenerating(false);
        logger.log(`✅ Generated ${detailed.length} comprehensive test cases following AI guidelines`);
      }, 1800);
    };
    
    return (
      <div style={{ background: "#FFFFFF", borderRadius: 16, padding: "24px 26px 32px", boxShadow: "0 2px 8px rgba(0,0,0,0.06), 0 1px 3px rgba(0,0,0,0.04)", border: "1px solid #E5E7EB" }}>
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 8 }}>
          <h2 style={{ margin: 0, fontSize: 19, fontWeight: 800, color: "#111827", letterSpacing: "-0.4px" }}>Generate Test Cases</h2>
          
          {/* Mode Toggle */}
          <div style={{ display: "flex", gap: 6, background: "#f3f4f6", padding: 4, borderRadius: 6 }}>
            <button onClick={() => setGenerationMode("custom")} style={{ padding: "6px 14px", borderRadius: 4, border: "none", background: generationMode === "custom" ? "#ffffff" : "transparent", color: generationMode === "custom" ? "#1a1a2e" : "#6b7280", fontWeight: 600, fontSize: 12, cursor: "pointer", boxShadow: generationMode === "custom" ? "0 1px 2px rgba(0,0,0,0.05)" : "none" }}>
              📝 Custom Mode
            </button>
            <button onClick={() => setGenerationMode("detailed")} style={{ padding: "6px 14px", borderRadius: 4, border: "none", background: generationMode === "detailed" ? "#ffffff" : "transparent", color: generationMode === "detailed" ? "#1a1a2e" : "#6b7280", fontWeight: 600, fontSize: 12, cursor: "pointer", boxShadow: generationMode === "detailed" ? "0 1px 2px rgba(0,0,0,0.05)" : "none" }}>
              🤖 AI Detailed Mode
            </button>
          </div>
        </div>
        
        <p style={{ margin: "0 0 20px", fontSize: 12.5, color: "#718096" }}>
          {generationMode === "custom" 
            ? "Describe your testing requirements and let AI generate comprehensive test cases" 
            : "AI-powered detailed test case generation based on your selections"}
        </p>

        {generationMode === "custom" ? (
          <>
            {/* Primary Prompt Input */}
            <div style={{ marginBottom: 20 }}>
              <label style={{ display: "block", fontSize: 13, fontWeight: 700, color: "#111827", marginBottom: 8 }}>
                Test Scenario / Prompt <span style={{ color: "#ef4444" }}>*</span>
              </label>
              <textarea 
                value={prompt} 
                onChange={(e) => {
                  const newValue = e.target.value;
                  setPrompt(newValue);
                  // 🔥 Clear error when user starts typing again
                  if (promptError && newValue.trim().length > 0) {
                    setPromptError("");
                  }
                }}
                onBlur={() => {
                  // 🔥 Validate on blur (when user leaves the field)
                  if (prompt.trim().length > 0) {
                    const validation = validatePrompt(prompt);
                    if (!validation.valid) {
                      setPromptError(validation.error);
                    }
                  }
                }}
                placeholder="Enter your requirement here... Example: Validate login API with edge cases for different user roles and authentication methods"
                style={{ 
                  width: "100%", 
                  minHeight: 100, 
                  padding: "14px 16px", 
                  border: promptError ? "2px solid #ef4444" : (prompt.trim() === "" && isGenerating === false ? "2px solid #e5e7eb" : "2px solid #2563eb"), 
                  borderRadius: 8, 
                  fontSize: 13.5, 
                  fontFamily: "inherit", 
                  boxSizing: "border-box", 
                  resize: "vertical",
                  background: "#ffffff",
                  transition: "border 0.2s",
                  lineHeight: 1.6
                }}
              />
              {/* 🔥 Error Message Display */}
              {promptError && (
                <div style={{ 
                  marginTop: 8, 
                  padding: "10px 14px", 
                  background: "#fef2f2", 
                  border: "1px solid #fecaca", 
                  borderRadius: 6,
                  fontSize: 12,
                  color: "#991b1b",
                  lineHeight: 1.6,
                  whiteSpace: "pre-line"
                }}>
                  <div style={{ fontWeight: 700, marginBottom: 4, display: "flex", alignItems: "center", gap: 6 }}>
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#dc2626" strokeWidth="2">
                      <circle cx="12" cy="12" r="10"/>
                      <line x1="12" y1="8" x2="12" y2="12"/>
                      <line x1="12" y1="16" x2="12.01" y2="16"/>
                    </svg>
                    Invalid Input
                  </div>
                  {promptError}
                </div>
              )}
              {/* Normal hint - only show when no error */}
              {!promptError && (
                <div style={{ marginTop: 6, fontSize: 11, color: "#6b7280" }}>
                  💡 Be specific about what you want to test. AI will automatically select the best test types.
                </div>
              )}
            </div>

            {/* Preview Panel */}
            {Object.keys(configuredSources).filter(k => sourceStatuses[k]?.status === 'connected').length > 0 && (
              <>
                {/* Selected Files Display */}
                {selectedSharePointFiles.size > 0 && (
                  <div style={{ marginBottom: 12, padding: "12px 14px", background: "#f0fdf4", border: "1px solid #86efac", borderRadius: 6 }}>
                    <div style={{ fontSize: 12, fontWeight: 700, color: "#166534", marginBottom: 8, display: "flex", alignItems: "center", gap: 6 }}>
                      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#166534" strokeWidth="2">
                        <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/>
                        <polyline points="22 4 12 14.01 9 11.01"/>
                      </svg>
                      📂 Selected Files ({selectedSharePointFiles.size})
                    </div>
                    <div style={{ maxHeight: 120, overflowY: "auto", fontSize: 11, color: "#166534", lineHeight: 1.7 }}>
                      {getValidatedSelectedFiles().slice(0, 10).map((file, idx) => (
                        <div key={idx} style={{ padding: "3px 0", display: "flex", alignItems: "center", gap: 6 }}>
                          <span style={{ color: "#16a34a", fontWeight: 600 }}>✓</span>
                          <span style={{ fontWeight: 600 }}>{file.name}</span>
                          {file.path && <span style={{ color: "#059669", fontSize: 10 }}>({file.path})</span>}
                        </div>
                      ))}
                      {getValidatedSelectedFiles().length > 10 && (
                        <div style={{ padding: "3px 0", color: "#16a34a", fontStyle: "italic" }}>
                          ... and {getValidatedSelectedFiles().length - 10} more files
                        </div>
                      )}
                      {getValidatedSelectedFiles().length === 0 && selectedSharePointFiles.size > 0 && (
                        <div style={{ padding: "6px 10px", background: "#fef3c7", border: "1px solid #fbbf24", borderRadius: 4, fontSize: 10, color: "#92400e", marginTop: 6 }}>
                          ⚠️ Warning: {selectedSharePointFiles.size} file(s) selected but not found in current tree. Try browsing the SharePoint folder again to refresh the file list.
                        </div>
                      )}
                    </div>
                    <div style={{ marginTop: 8, padding: "6px 10px", background: "#dcfce7", borderRadius: 4, fontSize: 10, color: "#166534", fontWeight: 600 }}>
                      🎯 Tests will be generated ONLY for these files
                    </div>
                  </div>
                )}
                
                {/* Warning when no files selected */}
                {selectedSharePointFiles.size === 0 && Object.keys(configuredSources).includes('sharepoint') && (
                  <div style={{ marginBottom: 12, padding: "12px 14px", background: "#fef3c7", border: "1px solid #fbbf24", borderRadius: 6 }}>
                    <div style={{ fontSize: 12, fontWeight: 700, color: "#92400e", marginBottom: 6, display: "flex", alignItems: "center", gap: 6 }}>
                      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#92400e" strokeWidth="2">
                        <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/>
                        <line x1="12" y1="9" x2="12" y2="13"/>
                        <line x1="12" y1="17" x2="12.01" y2="17"/>
                      </svg>
                      ⚠️ No Files Selected - Broad Scope
                    </div>
                    <div style={{ fontSize: 11, color: "#92400e", lineHeight: 1.6 }}>
                      You haven't selected any specific files. Tests will be generated for <strong>all available SharePoint files</strong>, which may result in a large test suite.
                    </div>
                    <div style={{ marginTop: 8, padding: "6px 10px", background: "#fef9c3", borderRadius: 4, fontSize: 10, color: "#92400e", fontWeight: 600 }}>
                      💡 Tip: Select specific files in the "Data Sources" tab for focused test generation
                    </div>
                  </div>
                )}
              </>
            )}

            <div style={{ display: "flex", gap: 12 }}>
              <button 
                onClick={generateTests} 
                disabled={
                  isGenerating || 
                  Object.keys(configuredSources).filter(k => sourceStatuses[k]?.status === 'connected').length === 0 || 
                  (generationMode === "custom" && (prompt.trim() === "" || promptError !== "")) ||
                  (generationMode === "detailed" && selectedTestTypes.length === 0)
                } 
                style={{ 
                  flex: 1, 
                  padding: "13px 16px", 
                  borderRadius: 8, 
                  border: "none", 
                  background: isGenerating 
                    ? "linear-gradient(135deg, #9CA3AF 0%, #6B7280 100%)" 
                    : "linear-gradient(135deg, #2563EB 0%, #1E40AF 100%)", 
                  color: "#ffffff", 
                  fontWeight: 700, 
                  fontSize: 13.5, 
                  cursor: isGenerating || (generationMode === "custom" && (prompt.trim() === "" || promptError !== "")) ? "not-allowed" : "pointer",
                  boxShadow: isGenerating ? "none" : "0 4px 12px rgba(37,99,235,0.3)",
                  transition: "all 0.2s",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  gap: 8,
                  opacity: (generationMode === "custom" && (prompt.trim() === "" || promptError !== "")) ? 0.5 : 1
                }}>
                {isGenerating ? (
                  <>
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" style={{ animation: "spin 1s linear infinite" }}>
                      <circle cx="12" cy="12" r="10" opacity="0.25"/>
                      <path d="M12 2a10 10 0 0 1 10 10" opacity="0.75"/>
                    </svg>
                    Generating tests for {selectedTestTypes.length} {selectedTestTypes.length === 1 ? 'category' : 'categories'}...
                  </>
                ) : (
                  <>
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
                      <path d="M12 2v20M2 12h20"/>
                    </svg>
                    Generate Test Cases
                  </>
                )}
              </button>
              {generatedTests.length > 0 && (
                <button onClick={() => { setActivePage("execute"); setActiveTestCategory("ai-generated"); }} style={{ padding: "11px 22px", borderRadius: 8, border: "2px solid #2563EB", background: "#ffffff", color: "#2563EB", fontWeight: 700, fontSize: 13, cursor: "pointer", transition: "all 0.2s" }}>
                  Continue to Execute →
                </button>
              )}
            </div>

            {Object.keys(configuredSources).filter(k => sourceStatuses[k]?.status === 'connected').length === 0 && (
              <div style={{ marginTop: 16, padding: "12px 16px", borderRadius: 6, background: "#fef3c7", border: "1px solid #fbbf24", color: "#92400e", fontSize: 12 }}>
                <strong>⚠️ No Connected Sources:</strong> Please connect a data source in the Configure Sources tab.
              </div>
            )}

            {generatedTests.length > 0 && (
              <div style={{ marginTop: 24, paddingTop: 20, borderTop: "2px solid #E5E7EB" }}>
                <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 16 }}>
                  <div style={{ fontWeight: 700, fontSize: 15.5, color: "#111827", display: "flex", alignItems: "center", gap: 8 }}>
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#10b981" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                      <polyline points="20 6 9 17 4 12"/>
                    </svg>
                    {generatedTests.length} Test Case{generatedTests.length > 1 ? "s" : ""} Generated
                  </div>
                  <button onClick={exportGeneratedTestsToCSV} style={{ padding: "8px 16px", borderRadius: 6, border: "none", background: "linear-gradient(135deg, #10B981 0%, #059669 100%)", color: "#ffffff", fontSize: 11.5, fontWeight: 700, cursor: "pointer", boxShadow: "0 2px 8px rgba(16,185,129,0.25)" }}>
                    <svg width="13" height="13" style={{ display: "inline-block", marginRight: 6 }} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
                      <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
                      <polyline points="7 10 12 15 17 10"/>
                      <line x1="12" y1="15" x2="12" y2="3"/>
                    </svg>
                    Export to CSV
                  </button>
                </div>

                {/* SEARCH & FILTERS - Enterprise Feature */}
                <div style={{ marginBottom: 16, padding: "14px 16px", background: "#F9FAFB", border: "1px solid #E5E7EB", borderRadius: 8, display: "flex", flexWrap: "wrap", gap: 10, alignItems: "center" }}>
                  {/* Search Bar */}
                  <div style={{ flex: "1 1 300px", minWidth: "250px", position: "relative" }}>
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#6B7280" strokeWidth="2" style={{ position: "absolute", left: 12, top: "50%", transform: "translateY(-50%)", zIndex: 1 }}>
                      <circle cx="11" cy="11" r="8"/>
                      <path d="M21 21l-4.35-4.35"/>
                    </svg>
                    <input 
                      type="text" 
                      placeholder="🔍 Search test cases by name, category, or priority..."
                      style={{ 
                        width: "100%", 
                        padding: "10px 12px 10px 38px", 
                        border: "1.5px solid #D1D5DB", 
                        borderRadius: 6, 
                        fontSize: 12.5, 
                        fontFamily: "inherit",
                        outline: "none",
                        transition: "border-color 0.2s",
                        boxSizing: "border-box"
                      }}
                      onFocus={(e) => e.target.style.borderColor = "#2563EB"}
                      onBlur={(e) => e.target.style.borderColor = "#D1D5DB"}
                    />
                  </div>
                  
                  {/* Filter Dropdowns */}
                  <select style={{ padding: "10px 12px", borderRadius: 6, border: "1.5px solid #D1D5DB", fontSize: 11.5, fontWeight: 600, color: "#374151", background: "#ffffff", cursor: "pointer", outline: "none", minWidth: "130px" }}>
                    <option>All Categories</option>
                    <option>Data Validation</option>
                    <option>Security</option>
                    <option>Performance</option>
                  </select>
                  
                  <select style={{ padding: "10px 12px", borderRadius: 6, border: "1.5px solid #D1D5DB", fontSize: 11.5, fontWeight: 600, color: "#374151", background: "#ffffff", cursor: "pointer", outline: "none", minWidth: "120px" }}>
                    <option>All Priorities</option>
                    <option>🔴 High</option>
                    <option>🟡 Medium</option>
                    <option>🟢 Low</option>
                  </select>
                  
                  <select style={{ padding: "10px 12px", borderRadius: 6, border: "1.5px solid #D1D5DB", fontSize: 11.5, fontWeight: 600, color: "#374151", background: "#ffffff", cursor: "pointer", outline: "none", minWidth: "115px" }}>
                    <option>All Sources</option>
                    <option>SharePoint</option>
                    <option>Jira</option>
                    <option>Azure</option>
                    <option>GitHub</option>
                  </select>
                </div>

                {/* Test Cases Table */}
                <div style={{ border: "1px solid #E5E7EB", borderRadius: 12, overflow: "hidden", boxShadow: "0 4px 12px rgba(0,0,0,0.08)" }}>
                  <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 12 }}>
                    <thead style={{ background: "linear-gradient(180deg, #F9FAFB 0%, #F3F4F6 100%)", position: "sticky", top: 0, zIndex: 10, boxShadow: "0 2px 4px rgba(0,0,0,0.06)" }}>
                      <tr>
                        <th style={{ padding: "12px 16px", textAlign: "left", borderBottom: "2px solid #E5E7EB", color: "#374151", fontWeight: 700, fontSize: 11, textTransform: "uppercase", letterSpacing: 0.5, width: "6%" }}>TC ID</th>
                        <th style={{ padding: "12px 16px", textAlign: "left", borderBottom: "2px solid #E5E7EB", color: "#374151", fontWeight: 700, fontSize: 11, textTransform: "uppercase", letterSpacing: 0.5, width: "10%" }}>Category</th>
                        <th style={{ padding: "12px 16px", textAlign: "left", borderBottom: "2px solid #E5E7EB", color: "#374151", fontWeight: 700, fontSize: 11, textTransform: "uppercase", letterSpacing: 0.5, width: "9%" }}>Test Type</th>
                        <th style={{ padding: "12px 16px", textAlign: "left", borderBottom: "2px solid #E5E7EB", color: "#374151", fontWeight: 700, fontSize: 11, textTransform: "uppercase", letterSpacing: 0.5, width: "14%" }}>Test Scenario</th>
                        <th style={{ padding: "12px 16px", textAlign: "left", borderBottom: "2px solid #E5E7EB", color: "#374151", fontWeight: 700, fontSize: 11, textTransform: "uppercase", letterSpacing: 0.5, width: "14%" }}>Test Case</th>
                        <th style={{ padding: "12px 16px", textAlign: "left", borderBottom: "2px solid #E5E7EB", color: "#374151", fontWeight: 700, fontSize: 11, textTransform: "uppercase", letterSpacing: 0.5, width: "6%" }}>Priority</th>
                        <th style={{ padding: "12px 16px", textAlign: "left", borderBottom: "2px solid #E5E7EB", color: "#374151", fontWeight: 700, fontSize: 11, textTransform: "uppercase", letterSpacing: 0.5, width: "12%" }}>Test Data</th>
                        <th style={{ padding: "12px 16px", textAlign: "left", borderBottom: "2px solid #E5E7EB", color: "#374151", fontWeight: 700, fontSize: 11, textTransform: "uppercase", letterSpacing: 0.5, width: "14%" }}>Test Steps</th>
                        <th style={{ padding: "12px 16px", textAlign: "left", borderBottom: "2px solid #E5E7EB", color: "#374151", fontWeight: 700, fontSize: 11, textTransform: "uppercase", letterSpacing: 0.5, width: "15%" }}>Expected Result</th>
                      </tr>
                    </thead>
                    <tbody>
                      {generatedTests.map((test, idx) => (
                          <tr 
                            key={idx} 
                            style={{ 
                              background: idx % 2 === 0 ? "#ffffff" : "#f9fafb",
                              cursor: "pointer",
                              transition: "background-color 0.15s ease"
                            }}
                            onMouseEnter={(e) => e.currentTarget.style.background = "#f0f9ff"}
                            onMouseLeave={(e) => e.currentTarget.style.background = idx % 2 === 0 ? "#ffffff" : "#f9fafb"}
                            onClick={() => setTestDetailModal(test.id)}
                          >
                            <td style={{ padding: "12px 16px", borderBottom: "1px solid #e5e7eb", color: "#3b82f6", fontWeight: 700, fontSize: 10.5, fontFamily: "monospace" }}>
                              {test.tc_id || test.id}
                            </td>
                            <td style={{ padding: "12px 16px", borderBottom: "1px solid #e5e7eb" }}>
                              <span style={{ 
                                display: "inline-block",
                                padding: "4px 10px", 
                                borderRadius: 5, 
                                background: "#eff6ff", 
                                border: "1px solid #bfdbfe", 
                                color: "#1e40af", 
                                fontSize: 11, 
                                fontWeight: 600 
                              }}>
                                {test.category || test.type}
                              </span>
                            </td>
                            <td style={{ padding: "12px 16px", borderBottom: "1px solid #e5e7eb" }}>
                              {(() => {
                                const testType = test.test_type || test.testType || 'Functional';
                                const typeStyles = {
                                  'Positive': { bg: '#D1FAE5', color: '#065F46', border: '#86EFAC' },
                                  'Negative': { bg: '#FEE2E2', color: '#991B1B', border: '#FCA5A5' },
                                  'Boundary': { bg: '#FEF3C7', color: '#92400E', border: '#FCD34D' },
                                  'Edge Case': { bg: '#E0E7FF', color: '#3730A3', border: '#A5B4FC' },
                                  'Performance': { bg: '#FCE7F3', color: '#831843', border: '#F9A8D4' },
                                  'Security': { bg: '#FEF2F2', color: '#7F1D1D', border: '#FECACA' }
                                };
                                const style = typeStyles[testType] || { bg: '#F3F4F6', color: '#374151', border: '#D1D5DB' };
                                
                                return (
                                  <span style={{ 
                                    display: "inline-block",
                                    padding: "4px 10px", 
                                    borderRadius: 5, 
                                    background: style.bg, 
                                    border: `1px solid ${style.border}`, 
                                    color: style.color, 
                                    fontSize: 10.5, 
                                    fontWeight: 600,
                                    whiteSpace: "nowrap"
                                  }}>
                                    {testType}
                                  </span>
                                );
                              })()}
                            </td>
                            <td style={{ padding: "12px 16px", borderBottom: "1px solid #e5e7eb", color: "#374151", fontSize: 11, lineHeight: 1.5 }}>
                              {test.test_scenario || test.test_item || ''}
                            </td>
                            <td style={{ padding: "12px 16px", borderBottom: "1px solid #e5e7eb", color: "#111827", fontWeight: 500, fontSize: 11, lineHeight: 1.5 }}>
                              {test.description || test.test_case || ''}
                            </td>
                            <td style={{ padding: "12px 16px", borderBottom: "1px solid #e5e7eb" }}>
                              {test.priority && (
                                <span style={{ 
                                  padding: "5px 10px", 
                                  borderRadius: 6, 
                                  background: test.priority === "Critical" ? "#FEE2E2" : test.priority === "High" ? "#FEF3C7" : test.priority === "Medium" ? "#FEF9C3" : "#DCFCE7",
                                  color: test.priority === "Critical" ? "#991B1B" : test.priority === "High" ? "#92400E" : test.priority === "Medium" ? "#854D0E" : "#065F46",
                                  fontSize: 10.5, 
                                  fontWeight: 700,
                                  border: test.priority === "Critical" ? "1px solid #FCA5A5" : test.priority === "High" ? "1px solid #FCD34D" : test.priority === "Medium" ? "1px solid #FDE047" : "1px solid #86EFAC",
                                  display: "inline-flex",
                                  alignItems: "center",
                                  gap: 4
                                }}>
                                  {test.priority === "Critical" && "🔴"}
                                  {test.priority === "High" && "🔶"}
                                  {test.priority === "Medium" && "🟡"}
                                  {test.priority === "Low" && "🟢"}
                                  {test.priority}
                                </span>
                              )}
                            </td>
                            <td style={{ padding: "12px 16px", borderBottom: "1px solid #e5e7eb" }} onClick={(e) => e.stopPropagation()}>
                              <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
                                <div style={{ 
                                  color: "#374151", 
                                  fontSize: 11, 
                                  fontWeight: 500, 
                                  lineHeight: 1.5,
                                  maxHeight: "60px",
                                  overflow: "auto",
                                  padding: "6px 10px",
                                  background: "#f9fafb",
                                  borderRadius: 6,
                                  border: "1px solid #e5e7eb"
                                }}>
                                  {test.test_data || test.sample_data || test.sample_test_data || "No test data available"}
                                </div>
                                <button
                                  onClick={(e) => {
                                    e.stopPropagation();
                                    console.log('🎯 Generate Tests Page - Variance button clicked');
                                    console.log('🔍 Test object:', test);
                                    console.log('🔍 Test data fields:', {
                                      test_data: test.test_data,
                                      sample_data: test.sample_data,
                                      sample_test_data: test.sample_test_data
                                    });
                                    setCurrentTestForVariance(test);
                                    setQueryVariants(test.query_variants || []);
                                    setVarianceModalOpen(true);
                                  }}
                                  style={{
                                    padding: "6px 12px",
                                    background: "linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)",
                                    color: "#fff",
                                    border: "none",
                                    borderRadius: 6,
                                    fontSize: 10.5,
                                    fontWeight: 600,
                                    cursor: "pointer",
                                    boxShadow: "0 2px 4px rgba(37, 99, 235, 0.2)",
                                    transition: "all 0.2s ease",
                                    display: "flex",
                                    alignItems: "center",
                                    gap: 6,
                                    justifyContent: "center"
                                  }}
                                  onMouseEnter={(e) => {
                                    e.currentTarget.style.transform = "translateY(-1px)";
                                    e.currentTarget.style.boxShadow = "0 4px 8px rgba(37, 99, 235, 0.3)";
                                  }}
                                  onMouseLeave={(e) => {
                                    e.currentTarget.style.transform = "translateY(0)";
                                    e.currentTarget.style.boxShadow = "0 2px 4px rgba(37, 99, 235, 0.2)";
                                  }}
                                >
                                  <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                                    <polyline points="16 18 22 12 16 6"></polyline>
                                    <polyline points="8 6 2 12 8 18"></polyline>
                                  </svg>
                                  Generate Variance
                                </button>
                              </div>
                            </td>
                            <td style={{ padding: "12px 16px", borderBottom: "1px solid #e5e7eb", color: "#6b7280", fontSize: 10.5, lineHeight: 1.7, verticalAlign: "top" }}>
                              <div style={{ maxHeight: "120px", overflow: "auto" }}>
                                {Array.isArray(test.steps) ? (
                                  <ol style={{ margin: 0, paddingLeft: 18, listStylePosition: "outside" }}>
                                    {test.steps.map((step, idx) => {
                                      // Remove existing numbering (e.g., "1. ", "2. ", "1.1 ", etc.)
                                      const cleanStep = typeof step === 'string' ? step.replace(/^\d+(\.\d+)*\.?\s*/, '').trim() : step;
                                      return cleanStep ? <li key={idx} style={{ marginBottom: 4 }}>{cleanStep}</li> : null;
                                    })}
                                  </ol>
                                ) : (
                                  test.steps
                                )}
                              </div>
                            </td>
                            <td style={{ padding: "12px 16px", borderBottom: "1px solid #e5e7eb", color: "#059669", fontSize: 10.5, fontWeight: 500, lineHeight: 1.6, verticalAlign: "top" }}>
                              <div style={{ maxHeight: "180px", overflow: "auto" }}>
                                {(() => {
                                  const expectedResult = test.expected_result || "N/A";
                                  if (expectedResult === "N/A") return expectedResult;
                                  
                                  // Split by common delimiters: checkmarks, bullet points, newlines, or numbered lists
                                  const items = expectedResult
                                    .split(/(?:✓|✔|•|◦|\n|(?:\d+\.))\s*/)
                                    .map(item => item.trim())
                                    .filter(item => item.length > 0);
                                  
                                  return (
                                    <>
                                      {/* Expected Result Content */}
                                      {items.length > 1 ? (
                                        <ul style={{ margin: 0, paddingLeft: 18, listStyleType: "disc" }}>
                                          {items.map((item, i) => (
                                            <li key={i} style={{ marginBottom: 6, lineHeight: 1.5 }}>
                                              {item}
                                            </li>
                                          ))}
                                        </ul>
                                      ) : (
                                        <div style={{ lineHeight: 1.6, marginBottom: test.has_citations ? 12 : 0 }}>{expectedResult}</div>
                                      )}
                                      
                                      {/* 📄 CITATIONS / SOURCE ATTRIBUTION */}
                                      {test.has_citations && test.citations && test.citations.length > 0 && (
                                        <div style={{ 
                                          marginTop: 12, 
                                          paddingTop: 10, 
                                          borderTop: "1px solid #e5e7eb",
                                          fontSize: 10
                                        }}>
                                          <div style={{ 
                                            display: "flex", 
                                            alignItems: "center", 
                                            gap: 4, 
                                            marginBottom: 6,
                                            color: "#6b7280",
                                            fontWeight: 600
                                          }}>
                                            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                                              <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                                              <polyline points="14 2 14 8 20 8"></polyline>
                                              <line x1="16" y1="13" x2="8" y2="13"></line>
                                              <line x1="16" y1="17" x2="8" y2="17"></line>
                                              <polyline points="10 9 9 9 8 9"></polyline>
                                            </svg>
                                            Sources:
                                          </div>
                                          {(() => {
                                            // Deduplicate citations by filename + page_number
                                            const uniqueCitations = [];
                                            const seen = new Set();
                                            
                                            test.citations.forEach(citation => {
                                              const key = `${citation.filename}|${citation.page_number}`;
                                              if (!seen.has(key)) {
                                                seen.add(key);
                                                uniqueCitations.push(citation);
                                              }
                                            });
                                            
                                            return (
                                              <>
                                                {uniqueCitations.slice(0, 3).map((citation, idx) => (
                                                  <div key={idx} style={{ 
                                                    marginBottom: 4,
                                                    padding: "4px 8px",
                                                    background: "#f0f9ff",
                                                    border: "1px solid #bae6fd",
                                                    borderRadius: 4,
                                                    color: "#0369a1",
                                                    fontSize: 9.5,
                                                    lineHeight: 1.4
                                                  }}>
                                                    <div style={{ fontWeight: 600 }}>
                                                      📄 {citation.filename}
                                                    </div>
                                                    {citation.page_number !== 'N/A' && (
                                                      <div style={{ color: "#075985", marginTop: 2 }}>
                                                        Page {citation.page_number}
                                                      </div>
                                                    )}
                                                  </div>
                                                ))}
                                                {uniqueCitations.length > 3 && (
                                                  <div style={{ 
                                                    fontSize: 9, 
                                                    color: "#6b7280", 
                                                    marginTop: 4,
                                                    fontStyle: "italic"
                                                  }}>
                                                    +{uniqueCitations.length - 3} more source{uniqueCitations.length - 3 > 1 ? 's' : ''}
                                                  </div>
                                                )}
                                              </>
                                            );
                                          })()}
                                        </div>
                                      )}
                                    </>
                                  );
                                })()}
                              </div>
                            </td>
                          </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
                
                {generatedTests.length > 30 && (
                  <div style={{ marginTop: 12, padding: "10px", background: "#f0f9ff", border: "1px solid #bae6fd", borderRadius: 6, textAlign: "center", fontSize: 12, color: "#0369a1" }}>
                    Showing first 30 of {generatedTests.length} test cases. View all in Execute tab.
                  </div>
                )}
              </div>
            )}
          </>
        ) : (
          <>
            {/* Detailed Mode Content */}
            <div style={{ background: "#f0f9ff", border: "1px solid #bae6fd", borderRadius: 8, padding: "16px", marginBottom: 20 }}>
              <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 10 }}>
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#0284c7" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/>
                </svg>
                <span style={{ fontSize: 13, fontWeight: 700, color: "#0369a1" }}>AI-Powered Detailed Generation</span>
              </div>
              <div style={{ fontSize: 12, color: "#075985", lineHeight: 1.6 }}>
                Based on your selected <strong>{selectedTestTypes.length} test type{selectedTestTypes.length > 1 ? "s" : ""}</strong>, 
                the AI will generate comprehensive test scenarios including positive/negative cases, edge cases, and security validations 
                for each checklist item automatically.
              </div>
            </div>

            {/* Configuration Summary */}
            <div style={{ marginBottom: 20 }}>
              <div style={{ fontSize: 12, fontWeight: 700, color: "#374151", marginBottom: 10, letterSpacing: 0.3 }}>GENERATION CONFIGURATION:</div>
              
              {/* Data Sources */}
              <div style={{ marginBottom: 14 }}>
                <div style={{ fontSize: 11, fontWeight: 600, color: "#6b7280", marginBottom: 6 }}>Data Sources Selected:</div>
                <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                  {Object.keys(configuredSources).filter(k => {
                    const status = sourceStatuses[k];
                    return configuredSources[k] && status?.status === 'connected';
                  }).map(sourceId => {
                    const source = SOURCES.find(s => s.id === sourceId);
                    const status = sourceStatuses[sourceId];
                    return source ? (
                      <div key={sourceId} style={{ padding: "5px 10px", borderRadius: 5, background: "#d1fae5", border: "1px solid #6ee7b7", fontSize: 11.5, fontWeight: 600, color: "#065f46", display: "flex", alignItems: "center", gap: 6 }}>
                        <source.Icon />
                        {source.name}
                        {status?.isMock && <span style={{ fontSize: 9, color: "#059669" }}>(mock)</span>}
                      </div>
                    ) : null;
                  })}
                  {Object.keys(configuredSources).filter(k => {
                    const status = sourceStatuses[k];
                    return configuredSources[k] && status?.status === 'connected';
                  }).length === 0 && (
                    <div style={{ padding: "5px 10px", borderRadius: 5, background: "#fef3c7", border: "1px solid #fcd34d", fontSize: 11.5, color: "#92400e" }}>
                      No sources connected
                    </div>
                  )}
                </div>
              </div>
              
              {/* Test Types */}
              <div>
                <div style={{ fontSize: 11, fontWeight: 600, color: "#6b7280", marginBottom: 6 }}>Test Types Selected ({selectedTestTypes.length}):</div>
                <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                  {selectedTestTypes.map(typeId => {
                    const testType = TEST_TYPES.find(t => t.id === typeId);
                    const checklist = TEST_CHECKLISTS[typeId];
                    return testType ? (
                      <div key={typeId} style={{ padding: "5px 10px", borderRadius: 5, background: "#eff6ff", border: "1px solid #bfdbfe", fontSize: 11.5, fontWeight: 600, color: "#1e40af" }}>
                        {testType.name} ({checklist ? checklist.length : 0} checks)
                      </div>
                    ) : null;
                  })}
                </div>
              </div>
            </div>

            {/* Generation Stats */}
            <div style={{ background: "#fef3c7", border: "1px solid #fcd34d", borderRadius: 8, padding: "14px 16px", marginBottom: 20 }}>
              <div style={{ fontSize: 12, color: "#92400e", lineHeight: 1.6 }}>
                <strong>Total Test Scenarios to Generate:</strong> {selectedTestTypes.reduce((sum, typeId) => {
                  const checklist = TEST_CHECKLISTS[typeId];
                  return sum + (checklist ? checklist.length * 3 : 0); // 3 scenarios per checklist item (positive + negative + edge case)
                }, 0)} scenarios
                <br/>
                <span style={{ fontSize: 11, fontStyle: "italic" }}>
                  Each checklist item generates 3 comprehensive test scenarios (Positive + Negative + Edge Case)
                </span>
              </div>
            </div>

            {/* Generate Button */}
            <div style={{ display: "flex", gap: 12 }}>
              <button 
                onClick={generateDetailedTests} 
                disabled={isGenerating || selectedTestTypes.length === 0} 
                style={{ flex: 1, padding: "12px", borderRadius: 6, border: "none", background: isGenerating ? "#9ca3af" : "linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)", color: "#ffffff", fontWeight: 700, fontSize: 13, cursor: isGenerating ? "not-allowed" : "pointer", display: "flex", alignItems: "center", justifyContent: "center", gap: 8 }}>
                {isGenerating ? (
                  <>
                    <span style={{ fontSize: 16 }}>⏳</span>
                    Generating Detailed Test Cases...
                  </>
                ) : (
                  <>
                    🤖 Generate {selectedTestTypes.reduce((sum, typeId) => sum + (TEST_CHECKLISTS[typeId]?.length || 0) * 3, 0)} Detailed Test Cases
                  </>
                )}
              </button>
              {detailedTestCases.length > 0 && (
                <button onClick={() => { setActivePage("execute"); setActiveTestCategory("ai-generated"); }} style={{ padding: "11px 22px", borderRadius: 6, border: "1px solid #d1d5db", background: "#ffffff", color: "#1a1a2e", fontWeight: 700, fontSize: 13, cursor: "pointer" }}>
                  Continue to Execute →
                </button>
              )}
            </div>

            {/* Generated Detailed Test Cases */}
            {detailedTestCases.length > 0 && (
              <div style={{ marginTop: 24, paddingTop: 20, borderTop: "2px solid #e8ecf0" }}>
                <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 16 }}>
                  <div style={{ fontWeight: 700, fontSize: 15, color: "#1a1a2e", display: "flex", alignItems: "center", gap: 8 }}>
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#10b981" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                      <polyline points="20 6 9 17 4 12"/>
                    </svg>
                    {detailedTestCases.length} Detailed Test Cases Generated
                  </div>
                  <button onClick={exportDetailedTestsToCSV} style={{ padding: "7px 14px", borderRadius: 5, border: "1px solid #10b981", background: "#10b981", color: "#ffffff", fontSize: 11, fontWeight: 700, cursor: "pointer" }}>
                    ↓ Export to CSV
                  </button>
                </div>

                {/* Test Cases Table */}
                <div style={{ border: "1px solid #e5e7eb", borderRadius: 8, overflow: "hidden" }}>
                  <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 12 }}>
                    <thead style={{ background: "#f9fafb" }}>
                      <tr>
                        <th style={{ padding: "12px 14px", textAlign: "left", borderBottom: "2px solid #e5e7eb", color: "#374151", fontWeight: 700, fontSize: 11, textTransform: "uppercase", letterSpacing: 0.5, width: "6%" }}>TC ID</th>
                        <th style={{ padding: "12px 14px", textAlign: "left", borderBottom: "2px solid #e5e7eb", color: "#374151", fontWeight: 700, fontSize: 11, textTransform: "uppercase", letterSpacing: 0.5, width: "12%" }}>Category</th>
                        <th style={{ padding: "12px 14px", textAlign: "left", borderBottom: "2px solid #e5e7eb", color: "#374151", fontWeight: 700, fontSize: 11, textTransform: "uppercase", letterSpacing: 0.5, width: "13%" }}>Checklist Item</th>
                        <th style={{ padding: "12px 14px", textAlign: "left", borderBottom: "2px solid #e5e7eb", color: "#374151", fontWeight: 700, fontSize: 11, textTransform: "uppercase", letterSpacing: 0.5, width: "8%" }}>Test Type</th>
                        <th style={{ padding: "12px 14px", textAlign: "left", borderBottom: "2px solid #e5e7eb", color: "#374151", fontWeight: 700, fontSize: 11, textTransform: "uppercase", letterSpacing: 0.5, width: "15%" }}>Test Scenario</th>
                        <th style={{ padding: "12px 14px", textAlign: "left", borderBottom: "2px solid #e5e7eb", color: "#374151", fontWeight: 700, fontSize: 11, textTransform: "uppercase", letterSpacing: 0.5, width: "15%" }}>Test Case</th>
                        <th style={{ padding: "12px 14px", textAlign: "left", borderBottom: "2px solid #e5e7eb", color: "#374151", fontWeight: 700, fontSize: 11, textTransform: "uppercase", letterSpacing: 0.5, width: "6%" }}>Priority</th>
                        <th style={{ padding: "12px 14px", textAlign: "left", borderBottom: "2px solid #e5e7eb", color: "#374151", fontWeight: 700, fontSize: 11, textTransform: "uppercase", letterSpacing: 0.5, width: "18%" }}>High Level Steps</th>
                        <th style={{ padding: "12px 14px", textAlign: "left", borderBottom: "2px solid #e5e7eb", color: "#374151", fontWeight: 700, fontSize: 11, textTransform: "uppercase", letterSpacing: 0.5, width: "12%" }}>Expected Result</th>
                      </tr>
                    </thead>
                    <tbody>
                      {detailedTestCases.slice(0, 30).map((testCase, idx) => (
                        <tr key={idx} style={{ background: idx % 2 === 0 ? "#ffffff" : "#f9fafb" }}>
                          <td style={{ padding: "10px 14px", borderBottom: "1px solid #e5e7eb", color: "#111827", fontWeight: 700, fontSize: 10.5, fontFamily: "monospace" }}>{testCase.id}</td>
                          <td style={{ padding: "10px 14px", borderBottom: "1px solid #e5e7eb", color: "#111827", fontWeight: 600, fontSize: 11.5 }}>{testCase.category}</td>
                          <td style={{ padding: "10px 14px", borderBottom: "1px solid #e5e7eb", color: "#4b5563", fontSize: 11.5 }}>{testCase.checklistItem}</td>
                          <td style={{ padding: "10px 14px", borderBottom: "1px solid #e5e7eb" }}>
                            <span style={{ 
                              padding: "3px 8px", 
                              borderRadius: 4, 
                              background: testCase.testType === "Positive" ? "#d1fae5" : testCase.testType === "Edge Case" ? "#fef3c7" : "#fee2e2", 
                              color: testCase.testType === "Positive" ? "#065f46" : testCase.testType === "Edge Case" ? "#92400e" : "#991b1b", 
                              fontSize: 10, 
                              fontWeight: 700 
                            }}>
                              {testCase.testType}
                            </span>
                          </td>
                          <td style={{ padding: "10px 14px", borderBottom: "1px solid #e5e7eb", color: "#374151", fontSize: 11.5, lineHeight: 1.5 }}>{testCase.test_scenario || testCase.scenario}</td>
                          <td style={{ padding: "10px 14px", borderBottom: "1px solid #e5e7eb", color: "#374151", fontSize: 11.5, lineHeight: 1.5 }}>{testCase.description || testCase.test_case || ''}</td>
                          <td style={{ padding: "10px 14px", borderBottom: "1px solid #e5e7eb" }}>
                            <span style={{ 
                              padding: "3px 8px", 
                              borderRadius: 4, 
                              background: testCase.priority === "High" ? "#fef3c7" : "#dbeafe", 
                              color: testCase.priority === "High" ? "#d97706" : "#2563eb", 
                              fontSize: 10, 
                              fontWeight: 600 
                            }}>
                              {testCase.priority}
                            </span>
                          </td>
                          <td style={{ padding: "10px 14px", borderBottom: "1px solid #e5e7eb", color: "#6b7280", fontSize: 10.5, lineHeight: 1.7, verticalAlign: "top" }}>
                            <div style={{ maxHeight: "120px", overflow: "auto" }}>
                              {testCase.steps && typeof testCase.steps === 'string' ? (
                                <ol style={{ margin: 0, paddingLeft: 18, listStylePosition: "outside" }}>
                                  {testCase.steps.split('\n').filter(s => s.trim()).map((step, idx) => {
                                    // Remove existing numbering (e.g., "1. ", "2. ", "1.1 ", etc.)
                                    const cleanStep = step.replace(/^\d+(\.\d+)*\.?\s*/, '').trim();
                                    return cleanStep ? <li key={idx} style={{ marginBottom: 4 }}>{cleanStep}</li> : null;
                                  })}
                                </ol>
                              ) : Array.isArray(testCase.steps) ? (
                                <ol style={{ margin: 0, paddingLeft: 18, listStylePosition: "outside" }}>
                                  {testCase.steps.map((step, idx) => {
                                    // Remove existing numbering from each step
                                    const cleanStep = typeof step === 'string' ? step.replace(/^\d+(\.\d+)*\.?\s*/, '').trim() : step;
                                    return cleanStep ? <li key={idx} style={{ marginBottom: 4 }}>{cleanStep}</li> : null;
                                  })}
                                </ol>
                              ) : (
                                testCase.steps
                              )}
                            </div>
                          </td>
                          <td style={{ padding: "10px 14px", borderBottom: "1px solid #e5e7eb", color: "#059669", fontSize: 10.5, fontWeight: 500, lineHeight: 1.5 }}>{testCase.expectedResult}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
                
                {detailedTestCases.length > 30 && (
                  <div style={{ marginTop: 12, textAlign: "center", fontSize: 12, color: "#6b7280" }}>
                    Showing 30 of {detailedTestCases.length} test cases • <span style={{ color: "#3b82f6", fontWeight: 600, cursor: "pointer" }}>Export all to view complete list</span>
                  </div>
                )}
              </div>
            )}
          </>
        )}
      </div>
    );
  };

  /* ═════════════════════════════════════════════════════════════════════════
     REVIEW TESTS PAGE - Test Case Review & Management Layer
  ═════════════════════════════════════════════════════════════════════════ */
  
  // Helper functions for test management
  const addManualTestCase = () => {
    if (!manualTestTitle || !manualTestCategory || !manualTestSteps || !manualTestExpectedResult) {
      alert("⚠️ Please fill in all required fields");
      return;
    }
    
    const newTest = {
      tc_id: `TC-MANUAL-${Date.now()}`,
      test_case: manualTestTitle,
      title: manualTestTitle,
      category: manualTestCategory,
      steps: manualTestSteps,
      expected_result: manualTestExpectedResult,
      priority: manualTestPriority || "Medium",
      source: "Manual",
      status: "Pending Review",
      created_at: new Date().toISOString(),
      modified_at: new Date().toISOString(),
      description: manualTestSteps
    };
    
    setGeneratedTests(prev => [...prev, newTest]);
    
    // Reset form
    setManualTestTitle("");
    setManualTestCategory("");
    setManualTestSteps("");
    setManualTestExpectedResult("");
    setManualTestPriority("Medium");
    setAddTestModalOpen(false);
    
    alert("✅ Manual test case added successfully!");
  };
  
  const editTestCase = (testId, updates) => {
    setGeneratedTests(prev => prev.map(test => {
      if (test.tc_id === testId) {
        return {
          ...test,
          ...updates,
          status: test.status === "AI Generated" || test.status === "Pending Review" ? "User Modified" : test.status,
          modified_at: new Date().toISOString()
        };
      }
      return test;
    }));
    
    setEditTestModalOpen(false);
    setCurrentEditingTest(null);
    alert("✅ Test case updated successfully!");
  };
  
  const deleteTestCase = (testIds) => {
    setGeneratedTests(prev => prev.filter(test => !testIds.includes(test.tc_id)));
    setDeleteConfirmModalOpen(false);
    setTestsToDelete([]);
    setReviewSelectedTests({});
    alert(`✅ Deleted ${testIds.length} test case(s)`);
  };
  
  const approveTestCase = (testId) => {
    setGeneratedTests(prev => prev.map(test => {
      if (test.tc_id === testId) {
        return { ...test, status: "Approved", modified_at: new Date().toISOString() };
      }
      return test;
    }));
  };
  
  const rejectTestCase = (testId) => {
    setGeneratedTests(prev => prev.map(test => {
      if (test.tc_id === testId) {
        return { ...test, status: "Rejected", modified_at: new Date().toISOString() };
      }
      return test;
    }));
  };
  
  const bulkApprove = () => {
    const selectedIds = Object.keys(reviewSelectedTests).filter(id => reviewSelectedTests[id]);
    if (selectedIds.length === 0) {
      alert("⚠️ Please select test cases to approve");
      return;
    }
    
    setGeneratedTests(prev => prev.map(test => {
      if (selectedIds.includes(test.tc_id)) {
        return { ...test, status: "Approved", modified_at: new Date().toISOString() };
      }
      return test;
    }));
    
    setReviewSelectedTests({});
    setReviewSelectAll(false);
    alert(`✅ Approved ${selectedIds.length} test case(s)`);
  };
  
  const bulkReject = () => {
    const selectedIds = Object.keys(reviewSelectedTests).filter(id => reviewSelectedTests[id]);
    if (selectedIds.length === 0) {
      alert("⚠️ Please select test cases to reject");
      return;
    }
    
    setGeneratedTests(prev => prev.map(test => {
      if (selectedIds.includes(test.tc_id)) {
        return { ...test, status: "Rejected", modified_at: new Date().toISOString() };
      }
      return test;
    }));
    
    setReviewSelectedTests({});
    setReviewSelectAll(false);
    alert(`✅ Rejected ${selectedIds.length} test case(s)`);
  };
  
  const bulkDelete = () => {
    const selectedIds = Object.keys(reviewSelectedTests).filter(id => reviewSelectedTests[id]);
    if (selectedIds.length === 0) {
      alert("⚠️ Please select test cases to delete");
      return;
    }
    
    setTestsToDelete(selectedIds);
    setDeleteConfirmModalOpen(true);
  };
  
  const openEditModal = (test) => {
    setCurrentEditingTest({
      ...test,
      editTitle: test.test_case || test.title,
      editCategory: test.category,
      editSteps: test.steps,
      editExpectedResult: test.expected_result,
      editPriority: test.priority || "Medium"
    });
    setEditTestModalOpen(true);
  };

  const renderReviewTestsPage = () => {
    // Filter and search tests
    let filteredTests = generatedTests;
    
    // Apply status filter
    if (reviewFilterStatus !== "All") {
      filteredTests = filteredTests.filter(test => test.status === reviewFilterStatus);
    }
    
    // Apply source filter
    if (reviewFilterSource !== "All") {
      filteredTests = filteredTests.filter(test => test.source === reviewFilterSource);
    }
    
    // Apply search
    if (reviewSearchQuery) {
      const query = reviewSearchQuery.toLowerCase();
      filteredTests = filteredTests.filter(test => 
        (test.test_case || test.title || "").toLowerCase().includes(query) ||
        (test.category || "").toLowerCase().includes(query) ||
        (test.steps || "").toLowerCase().includes(query)
      );
    }
    
    // Count statistics
    const stats = {
      total: generatedTests.length,
      approved: generatedTests.filter(t => t.status === "Approved").length,
      pending: generatedTests.filter(t => t.status === "Pending Review" || t.status === "AI Generated").length,
      modified: generatedTests.filter(t => t.status === "User Modified").length,
      rejected: generatedTests.filter(t => t.status === "Rejected").length,
      manual: generatedTests.filter(t => t.source === "Manual").length,
      ai: generatedTests.filter(t => t.source === "AI" || !t.source).length
    };
    
    const selectedCount = Object.values(reviewSelectedTests).filter(Boolean).length;
    
    return (
      <div style={{ flex: 1, display: "flex", flexDirection: "column", padding: "24px 32px", overflow: "auto", background: "linear-gradient(135deg, #FEFEFE 0%, #F9FAFB 100%)" }}>
        
        {/* Header */}
        <div style={{ marginBottom: 24 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 8 }}>
            <div style={{ width: 48, height: 48, borderRadius: 12, background: "linear-gradient(135deg, #8B5CF6 0%, #7C3AED 100%)", display: "flex", alignItems: "center", justifyContent: "center", boxShadow: "0 4px 14px rgba(139,92,246,0.4)" }}>
              <IcClipboard active={true} style={{ color: "#ffffff", width: 24, height: 24 }} />
            </div>
            <div>
              <h2 style={{ margin: 0, fontSize: 26, fontWeight: 800, color: "#1f2937", letterSpacing: "-0.5px" }}>Review & Manage Tests</h2>
              <p style={{ margin: "4px 0 0 0", fontSize: 13, color: "#6b7280", fontWeight: 500 }}>Review AI-generated tests, add manual cases, and approve for execution</p>
            </div>
          </div>
          
          {/* Statistics Cards */}
          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(140px, 1fr))", gap: 12, marginTop: 20 }}>
            <div style={{ background: "linear-gradient(135deg, #EFF6FF 0%, #DBEAFE 100%)", border: "1px solid #BFDBFE", borderRadius: 10, padding: "12px 16px" }}>
              <div style={{ fontSize: 11, color: "#1E40AF", fontWeight: 600, marginBottom: 4 }}>TOTAL TESTS</div>
              <div style={{ fontSize: 24, fontWeight: 800, color: "#1E3A8A" }}>{stats.total}</div>
            </div>
            <div style={{ background: "linear-gradient(135deg, #D1FAE5 0%, #A7F3D0 100%)", border: "1px solid #6EE7B7", borderRadius: 10, padding: "12px 16px" }}>
              <div style={{ fontSize: 11, color: "#065F46", fontWeight: 600, marginBottom: 4 }}>APPROVED</div>
              <div style={{ fontSize: 24, fontWeight: 800, color: "#047857" }}>{stats.approved}</div>
            </div>
            <div style={{ background: "linear-gradient(135deg, #FEF3C7 0%, #FDE68A 100%)", border: "1px solid #FCD34D", borderRadius: 10, padding: "12px 16px" }}>
              <div style={{ fontSize: 11, color: "#92400E", fontWeight: 600, marginBottom: 4 }}>PENDING</div>
              <div style={{ fontSize: 24, fontWeight: 800, color: "#B45309" }}>{stats.pending}</div>
            </div>
            <div style={{ background: "linear-gradient(135deg, #E0E7FF 0%, #C7D2FE 100%)", border: "1px solid #A5B4FC", borderRadius: 10, padding: "12px 16px" }}>
              <div style={{ fontSize: 11, color: "#3730A3", fontWeight: 600, marginBottom: 4 }}>MODIFIED</div>
              <div style={{ fontSize: 24, fontWeight: 800, color: "#4338CA" }}>{stats.modified}</div>
            </div>
            <div style={{ background: "linear-gradient(135deg, #FEE2E2 0%, #FECACA 100%)", border: "1px solid #FCA5A5", borderRadius: 10, padding: "12px 16px" }}>
              <div style={{ fontSize: 11, color: "#991B1B", fontWeight: 600, marginBottom: 4 }}>REJECTED</div>
              <div style={{ fontSize: 24, fontWeight: 800, color: "#B91C1C" }}>{stats.rejected}</div>
            </div>
            <div style={{ background: "linear-gradient(135deg, #F3E8FF 0%, #E9D5FF 100%)", border: "1px solid #D8B4FE", borderRadius: 10, padding: "12px 16px" }}>
              <div style={{ fontSize: 11, color: "#5B21B6", fontWeight: 600, marginBottom: 4 }}>MANUAL</div>
              <div style={{ fontSize: 24, fontWeight: 800, color: "#6B21A8" }}>{stats.manual}</div>
            </div>
          </div>
        </div>
        
        {/* Toolbar */}
        <div style={{ background: "#FFFFFF", border: "1px solid #E5E7EB", borderRadius: 12, padding: "16px 20px", marginBottom: 16, boxShadow: "0 2px 8px rgba(0,0,0,0.04)" }}>
          <div style={{ display: "flex", flexWrap: "wrap", gap: 12, alignItems: "center", justifyContent: "space-between" }}>
            
            {/* Left: Add Button */}
            <button
              onClick={() => setAddTestModalOpen(true)}
              style={{ padding: "10px 20px", background: "linear-gradient(135deg, #8B5CF6 0%, #7C3AED 100%)", color: "#ffffff", border: "none", borderRadius: 8, fontWeight: 700, fontSize: 13, cursor: "pointer", display: "flex", alignItems: "center", gap: 8, boxShadow: "0 4px 12px rgba(139,92,246,0.3)" }}>
              <span style={{ fontSize: 16 }}>+</span> Add Manual Test Case
            </button>
            
            {/* Middle: Search and Filters */}
            <div style={{ display: "flex", gap: 10, flex: 1, minWidth: 300 }}>
              <input
                type="text"
                placeholder="🔍 Search tests..."
                value={reviewSearchQuery}
                onChange={(e) => setReviewSearchQuery(e.target.value)}
                style={{ flex: 1, padding: "8px 12px", border: "1px solid #D1D5DB", borderRadius: 6, fontSize: 13 }}
              />
              <select
                value={reviewFilterStatus}
                onChange={(e) => setReviewFilterStatus(e.target.value)}
                style={{ padding: "8px 12px", border: "1px solid #D1D5DB", borderRadius: 6, fontSize: 13, fontWeight: 600 }}>
                <option value="All">All Status</option>
                <option value="AI Generated">AI Generated</option>
                <option value="User Modified">User Modified</option>
                <option value="Approved">Approved</option>
                <option value="Rejected">Rejected</option>
                <option value="Pending Review">Pending Review</option>
              </select>
              <select
                value={reviewFilterSource}
                onChange={(e) => setReviewFilterSource(e.target.value)}
                style={{ padding: "8px 12px", border: "1px solid #D1D5DB", borderRadius: 6, fontSize: 13, fontWeight: 600 }}>
                <option value="All">All Sources</option>
                <option value="AI">AI Generated</option>
                <option value="Manual">Manual</option>
              </select>
            </div>
            
            {/* Right: Bulk Actions */}
            {selectedCount > 0 && (
              <div style={{ display: "flex", gap: 8 }}>
                <button
                  onClick={bulkApprove}
                  style={{ padding: "8px 16px", background: "#10B981", color: "#ffffff", border: "none", borderRadius: 6, fontWeight: 600, fontSize: 12, cursor: "pointer" }}>
                  ✓ Approve ({selectedCount})
                </button>
                <button
                  onClick={bulkReject}
                  style={{ padding: "8px 16px", background: "#EF4444", color: "#ffffff", border: "none", borderRadius: 6, fontWeight: 600, fontSize: 12, cursor: "pointer" }}>
                  ✕ Reject ({selectedCount})
                </button>
                <button
                  onClick={bulkDelete}
                  style={{ padding: "8px 16px", background: "#6B7280", color: "#ffffff", border: "none", borderRadius: 6, fontWeight: 600, fontSize: 12, cursor: "pointer" }}>
                  🗑️ Delete ({selectedCount})
                </button>
              </div>
            )}
          </div>
        </div>
        
        {/* Test Cases Table */}
        {filteredTests.length === 0 ? (
          <div style={{ flex: 1, display: "flex", alignItems: "center", justifyContent: "center", flexDirection: "column", gap: 16 }}>
            <div style={{ fontSize: 60 }}>📋</div>
            <div style={{ fontSize: 18, fontWeight: 700, color: "#4B5563" }}>No Test Cases Found</div>
            <div style={{ fontSize: 13, color: "#9CA3AF", textAlign: "center", maxWidth: 400 }}>
              {generatedTests.length === 0 ? "Generate AI test cases or add manual tests to get started" : "Try adjusting your filters or search query"}
            </div>
            {generatedTests.length === 0 && (
              <button
                onClick={() => setActivePage("generate")}
                style={{ marginTop: 12, padding: "10px 20px", background: "#3B82F6", color: "#ffffff", border: "none", borderRadius: 8, fontWeight: 600, fontSize: 13, cursor: "pointer" }}>
                Generate Tests
              </button>
            )}
          </div>
        ) : (
          <div style={{ background: "#FFFFFF", border: "1px solid #E5E7EB", borderRadius: 12, overflow: "hidden", boxShadow: "0 2px 8px rgba(0,0,0,0.04)" }}>
            <div style={{ overflowX: "auto" }}>
              <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 12.5 }}>
                <thead style={{ background: "linear-gradient(135deg, #F9FAFB 0%, #F3F4F6 100%)", borderBottom: "2px solid #E5E7EB" }}>
                  <tr>
                    <th style={{ padding: "14px 16px", textAlign: "left", fontWeight: 700, color: "#374151", fontSize: 11, letterSpacing: "0.5px" }}>
                      <input
                        type="checkbox"
                        checked={reviewSelectAll}
                        onChange={(e) => {
                          const checked = e.target.checked;
                          setReviewSelectAll(checked);
                          const newSelected = {};
                          filteredTests.forEach(test => {
                            newSelected[test.tc_id] = checked;
                          });
                          setReviewSelectedTests(newSelected);
                        }}
                        style={{ cursor: "pointer", width: 16, height: 16 }}
                      />
                    </th>
                    <th style={{ padding: "14px 16px", textAlign: "left", fontWeight: 700, color: "#374151", fontSize: 11, letterSpacing: "0.5px" }}>TC ID</th>
                    <th style={{ padding: "14px 16px", textAlign: "left", fontWeight: 700, color: "#374151", fontSize: 11, letterSpacing: "0.5px" }}>TITLE</th>
                    <th style={{ padding: "14px 16px", textAlign: "left", fontWeight: 700, color: "#374151", fontSize: 11, letterSpacing: "0.5px" }}>CATEGORY</th>
                    <th style={{ padding: "14px 16px", textAlign: "left", fontWeight: 700, color: "#374151", fontSize: 11, letterSpacing: "0.5px" }}>SOURCE</th>
                    <th style={{ padding: "14px 16px", textAlign: "left", fontWeight: 700, color: "#374151", fontSize: 11, letterSpacing: "0.5px" }}>STATUS</th>
                    <th style={{ padding: "14px 16px", textAlign: "center", fontWeight: 700, color: "#374151", fontSize: 11, letterSpacing: "0.5px" }}>ACTIONS</th>
                  </tr>
                </thead>
                <tbody>
                  {filteredTests.map((test, idx) => {
                    const statusColors = {
                      "AI Generated": { bg: "#EFF6FF", border: "#BFDBFE", text: "#1E40AF" },
                      "User Modified": { bg: "#EDE9FE", border: "#C4B5FD", text: "#5B21B6" },
                      "Approved": { bg: "#D1FAE5", border: "#6EE7B7", text: "#065F46" },
                      "Rejected": { bg: "#FEE2E2", border: "#FCA5A5", text: "#991B1B" },
                      "Pending Review": { bg: "#FEF3C7", border: "#FCD34D", text: "#92400E" }
                    };
                    const sourceColors = {
                      "AI": { bg: "#DBEAFE", text: "#1E40AF" },
                      "Manual": { bg: "#F3E8FF", text: "#6B21A8" }
                    };
                    const status = test.status || "AI Generated";
                    const source = test.source || "AI";
                    const statusColor = statusColors[status] || statusColors["AI Generated"];
                    const sourceColor = sourceColors[source] || sourceColors["AI"];
                    
                    return (
                      <tr key={test.tc_id} style={{ borderBottom: "1px solid #F3F4F6", transition: "background 0.15s", background: reviewSelectedTests[test.tc_id] ? "#F9FAFB" : "#FFFFFF" }}
                          onMouseEnter={(e) => { if (!reviewSelectedTests[test.tc_id]) e.currentTarget.style.background = "#FAFBFC"; }}
                          onMouseLeave={(e) => { if (!reviewSelectedTests[test.tc_id]) e.currentTarget.style.background = "#FFFFFF"; }}>
                        <td style={{ padding: "12px 16px" }}>
                          <input
                            type="checkbox"
                            checked={reviewSelectedTests[test.tc_id] || false}
                            onChange={(e) => {
                              setReviewSelectedTests(prev => ({
                                ...prev,
                                [test.tc_id]: e.target.checked
                              }));
                            }}
                            style={{ cursor: "pointer", width: 16, height: 16 }}
                          />
                        </td>
                        <td style={{ padding: "12px 16px", fontWeight: 600, color: "#6B7280", fontFamily: "monospace", fontSize: 11 }}>{test.tc_id}</td>
                        <td style={{ padding: "12px 16px", color: "#111827", fontWeight: 600, maxWidth: 300 }}>
                          {test.test_case || test.title}
                        </td>
                        <td style={{ padding: "12px 16px", color: "#6B7280", fontWeight: 500 }}>{getCategoryName(test.category)}</td>
                        <td style={{ padding: "12px 16px" }}>
                          <span style={{ display: "inline-block", padding: "4px 10px", borderRadius: 12, background: sourceColor.bg, color: sourceColor.text, fontSize: 11, fontWeight: 700 }}>
                            {source}
                          </span>
                        </td>
                        <td style={{ padding: "12px 16px" }}>
                          <span style={{ display: "inline-block", padding: "4px 10px", borderRadius: 12, background: statusColor.bg, border: `1px solid ${statusColor.border}`, color: statusColor.text, fontSize: 11, fontWeight: 700 }}>
                            {status}
                          </span>
                        </td>
                        <td style={{ padding: "12px 16px" }}>
                          <div style={{ display: "flex", gap: 6, justifyContent: "center" }}>
                            {status !== "Approved" && (
                              <button
                                onClick={() => approveTestCase(test.tc_id)}
                                title="Approve"
                                style={{ padding: "6px 10px", background: "#10B981", color: "#ffffff", border: "none", borderRadius: 6, fontSize: 11, fontWeight: 600, cursor: "pointer" }}>
                                ✓
                              </button>
                            )}
                            {status !== "Rejected" && (
                              <button
                                onClick={() => rejectTestCase(test.tc_id)}
                                title="Reject"
                                style={{ padding: "6px 10px", background: "#EF4444", color: "#ffffff", border: "none", borderRadius: 6, fontSize: 11, fontWeight: 600, cursor: "pointer" }}>
                                ✕
                              </button>
                            )}
                            <button
                              onClick={() => openEditModal(test)}
                              title="Edit"
                              style={{ padding: "6px 10px", background: "#3B82F6", color: "#ffffff", border: "none", borderRadius: 6, fontSize: 11, fontWeight: 600, cursor: "pointer" }}>
                              ✏️
                            </button>
                            <button
                              onClick={() => {
                                setTestsToDelete([test.tc_id]);
                                setDeleteConfirmModalOpen(true);
                              }}
                              title="Delete"
                              style={{ padding: "6px 10px", background: "#6B7280", color: "#ffffff", border: "none", borderRadius: 6, fontSize: 11, fontWeight: 600, cursor: "pointer" }}>
                              🗑️
                            </button>
                          </div>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>
        )}
        
        {/* Info Box */}
        {generatedTests.length > 0 && (
          <div style={{ marginTop: 16, padding: "12px 16px", background: "linear-gradient(135deg, #EFF6FF 0%, #DBEAFE 100%)", border: "1px solid #BFDBFE", borderRadius: 10, fontSize: 12, color: "#1E40AF" }}>
            <div style={{ fontWeight: 700, marginBottom: 6 }}>💡 Enterprise Workflow Tip</div>
            <div style={{ color: "#1E3A8A" }}>
              Only <strong>Approved</strong> tests will appear in the Execute Validation page. Review and approve tests before execution to ensure quality and relevance.
            </div>
          </div>
        )}
        
        {/* Add Manual Test Modal */}
        {addTestModalOpen && (
          <div style={{ position: "fixed", top: 0, left: 0, right: 0, bottom: 0, background: "rgba(0,0,0,0.5)", display: "flex", alignItems: "center", justifyContent: "center", zIndex: 10000, padding: 20 }}>
            <div style={{ background: "#FFFFFF", borderRadius: 16, width: "100%", maxWidth: 600, maxHeight: "90vh", overflow: "auto", boxShadow: "0 20px 50px rgba(0,0,0,0.3)" }}>
              <div style={{ padding: "24px 28px", borderBottom: "1px solid #E5E7EB" }}>
                <h3 style={{ margin: 0, fontSize: 20, fontWeight: 800, color: "#1F2937" }}>Add Manual Test Case</h3>
                <p style={{ margin: "6px 0 0 0", fontSize: 13, color: "#6B7280" }}>Create a custom test case for your validation workflow</p>
              </div>
              <div style={{ padding: "24px 28px" }}>
                <div style={{ marginBottom: 18 }}>
                  <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#374151", marginBottom: 6 }}>Test Title *</label>
                  <input
                    type="text"
                    value={manualTestTitle}
                    onChange={(e) => setManualTestTitle(e.target.value)}
                    placeholder="E.g., Validate prompt injection prevention"
                    style={{ width: "100%", padding: "10px 12px", border: "1px solid #D1D5DB", borderRadius: 8, fontSize: 13, boxSizing: "border-box" }}
                  />
                </div>
                <div style={{ marginBottom: 18 }}>
                  <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#374151", marginBottom: 6 }}>Category *</label>
                  <select
                    value={manualTestCategory}
                    onChange={(e) => setManualTestCategory(e.target.value)}
                    style={{ width: "100%", padding: "10px 12px", border: "1px solid #D1D5DB", borderRadius: 8, fontSize: 13 }}>
                    <option value="">Select a category</option>
                    {TEST_TYPES.map(type => (
                      <option key={type.id} value={type.id}>{type.name}</option>
                    ))}
                  </select>
                </div>
                <div style={{ marginBottom: 18 }}>
                  <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#374151", marginBottom: 6 }}>Test Steps *</label>
                  <textarea
                    value={manualTestSteps}
                    onChange={(e) => setManualTestSteps(e.target.value)}
                    placeholder="Describe the test steps..."
                    rows={4}
                    style={{ width: "100%", padding: "10px 12px", border: "1px solid #D1D5DB", borderRadius: 8, fontSize: 13, boxSizing: "border-box", resize: "vertical", fontFamily: "inherit" }}
                  />
                </div>
                <div style={{ marginBottom: 18 }}>
                  <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#374151", marginBottom: 6 }}>Expected Result *</label>
                  <textarea
                    value={manualTestExpectedResult}
                    onChange={(e) => setManualTestExpectedResult(e.target.value)}
                    placeholder="Describe the expected outcome..."
                    rows={3}
                    style={{ width: "100%", padding: "10px 12px", border: "1px solid #D1D5DB", borderRadius: 8, fontSize: 13, boxSizing: "border-box", resize: "vertical", fontFamily: "inherit" }}
                  />
                </div>
                <div style={{ marginBottom: 18 }}>
                  <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#374151", marginBottom: 6 }}>Priority</label>
                  <select
                    value={manualTestPriority}
                    onChange={(e) => setManualTestPriority(e.target.value)}
                    style={{ width: "100%", padding: "10px 12px", border: "1px solid #D1D5DB", borderRadius: 8, fontSize: 13 }}>
                    <option value="High">High</option>
                    <option value="Medium">Medium</option>
                    <option value="Low">Low</option>
                  </select>
                </div>
              </div>
              <div style={{ padding: "16px 28px", borderTop: "1px solid #E5E7EB", display: "flex", gap: 12, justifyContent: "flex-end" }}>
                <button
                  onClick={() => {
                    setAddTestModalOpen(false);
                    setManualTestTitle("");
                    setManualTestCategory("");
                    setManualTestSteps("");
                    setManualTestExpectedResult("");
                    setManualTestPriority("Medium");
                  }}
                  style={{ padding: "10px 20px", background: "#F3F4F6", color: "#374151", border: "none", borderRadius: 8, fontWeight: 600, fontSize: 13, cursor: "pointer" }}>
                  Cancel
                </button>
                <button
                  onClick={addManualTestCase}
                  style={{ padding: "10px 20px", background: "linear-gradient(135deg, #8B5CF6 0%, #7C3AED 100%)", color: "#ffffff", border: "none", borderRadius: 8, fontWeight: 700, fontSize: 13, cursor: "pointer" }}>
                  Add Test Case
                </button>
              </div>
            </div>
          </div>
        )}
        
        {/* Edit Test Modal */}
        {editTestModalOpen && currentEditingTest && (
          <div style={{ position: "fixed", top: 0, left: 0, right: 0, bottom: 0, background: "rgba(0,0,0,0.5)", display: "flex", alignItems: "center", justifyContent: "center", zIndex: 10000, padding: 20 }}>
            <div style={{ background: "#FFFFFF", borderRadius: 16, width: "100%", maxWidth: 600, maxHeight: "90vh", overflow: "auto", boxShadow: "0 20px 50px rgba(0,0,0,0.3)" }}>
              <div style={{ padding: "24px 28px", borderBottom: "1px solid #E5E7EB" }}>
                <h3 style={{ margin: 0, fontSize: 20, fontWeight: 800, color: "#1F2937" }}>Edit Test Case</h3>
                <p style={{ margin: "6px 0 0 0", fontSize: 13, color: "#6B7280" }}>Modify test case details</p>
              </div>
              <div style={{ padding: "24px 28px" }}>
                <div style={{ marginBottom: 18 }}>
                  <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#374151", marginBottom: 6 }}>Test Title *</label>
                  <input
                    type="text"
                    value={currentEditingTest.editTitle}
                    onChange={(e) => setCurrentEditingTest(prev => ({ ...prev, editTitle: e.target.value }))}
                    style={{ width: "100%", padding: "10px 12px", border: "1px solid #D1D5DB", borderRadius: 8, fontSize: 13, boxSizing: "border-box" }}
                  />
                </div>
                <div style={{ marginBottom: 18 }}>
                  <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#374151", marginBottom: 6 }}>Category *</label>
                  <select
                    value={currentEditingTest.editCategory}
                    onChange={(e) => setCurrentEditingTest(prev => ({ ...prev, editCategory: e.target.value }))}
                    style={{ width: "100%", padding: "10px 12px", border: "1px solid #D1D5DB", borderRadius: 8, fontSize: 13 }}>
                    {TEST_TYPES.map(type => (
                      <option key={type.id} value={type.id}>{type.name}</option>
                    ))}
                  </select>
                </div>
                <div style={{ marginBottom: 18 }}>
                  <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#374151", marginBottom: 6 }}>Test Steps *</label>
                  <textarea
                    value={currentEditingTest.editSteps}
                    onChange={(e) => setCurrentEditingTest(prev => ({ ...prev, editSteps: e.target.value }))}
                    rows={4}
                    style={{ width: "100%", padding: "10px 12px", border: "1px solid #D1D5DB", borderRadius: 8, fontSize: 13, boxSizing: "border-box", resize: "vertical", fontFamily: "inherit" }}
                  />
                </div>
                <div style={{ marginBottom: 18 }}>
                  <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#374151", marginBottom: 6 }}>Expected Result *</label>
                  <textarea
                    value={currentEditingTest.editExpectedResult}
                    onChange={(e) => setCurrentEditingTest(prev => ({ ...prev, editExpectedResult: e.target.value }))}
                    rows={3}
                    style={{ width: "100%", padding: "10px 12px", border: "1px solid #D1D5DB", borderRadius: 8, fontSize: 13, boxSizing: "border-box", resize: "vertical", fontFamily: "inherit" }}
                  />
                </div>
                <div style={{ marginBottom: 18 }}>
                  <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#374151", marginBottom: 6 }}>Priority</label>
                  <select
                    value={currentEditingTest.editPriority}
                    onChange={(e) => setCurrentEditingTest(prev => ({ ...prev, editPriority: e.target.value }))}
                    style={{ width: "100%", padding: "10px 12px", border: "1px solid #D1D5DB", borderRadius: 8, fontSize: 13 }}>
                    <option value="High">High</option>
                    <option value="Medium">Medium</option>
                    <option value="Low">Low</option>
                  </select>
                </div>
              </div>
              <div style={{ padding: "16px 28px", borderTop: "1px solid #E5E7EB", display: "flex", gap: 12, justifyContent: "flex-end" }}>
                <button
                  onClick={() => {
                    setEditTestModalOpen(false);
                    setCurrentEditingTest(null);
                  }}
                  style={{ padding: "10px 20px", background: "#F3F4F6", color: "#374151", border: "none", borderRadius: 8, fontWeight: 600, fontSize: 13, cursor: "pointer" }}>
                  Cancel
                </button>
                <button
                  onClick={() => editTestCase(currentEditingTest.tc_id, {
                    test_case: currentEditingTest.editTitle,
                    title: currentEditingTest.editTitle,
                    category: currentEditingTest.editCategory,
                    steps: currentEditingTest.editSteps,
                    expected_result: currentEditingTest.editExpectedResult,
                    priority: currentEditingTest.editPriority
                  })}
                  style={{ padding: "10px 20px", background: "linear-gradient(135deg, #3B82F6 0%, #2563EB 100%)", color: "#ffffff", border: "none", borderRadius: 8, fontWeight: 700, fontSize: 13, cursor: "pointer" }}>
                  Save Changes
                </button>
              </div>
            </div>
          </div>
        )}
        
        {/* Delete Confirmation Modal */}
        {deleteConfirmModalOpen && (
          <div style={{ position: "fixed", top: 0, left: 0, right: 0, bottom: 0, background: "rgba(0,0,0,0.5)", display: "flex", alignItems: "center", justifyContent: "center", zIndex: 10000, padding: 20 }}>
            <div style={{ background: "#FFFFFF", borderRadius: 16, width: "100%", maxWidth: 450, boxShadow: "0 20px 50px rgba(0,0,0,0.3)" }}>
              <div style={{ padding: "24px 28px", borderBottom: "1px solid #E5E7EB" }}>
                <h3 style={{ margin: 0, fontSize: 20, fontWeight: 800, color: "#DC2626" }}>⚠️ Confirm Deletion</h3>
              </div>
              <div style={{ padding: "24px 28px" }}>
                <p style={{ margin: 0, fontSize: 14, color: "#4B5563", lineHeight: 1.6 }}>
                  Are you sure you want to delete <strong>{testsToDelete.length}</strong> test case(s)? This action cannot be undone.
                </p>
              </div>
              <div style={{ padding: "16px 28px", borderTop: "1px solid #E5E7EB", display: "flex", gap: 12, justifyContent: "flex-end" }}>
                <button
                  onClick={() => {
                    setDeleteConfirmModalOpen(false);
                    setTestsToDelete([]);
                  }}
                  style={{ padding: "10px 20px", background: "#F3F4F6", color: "#374151", border: "none", borderRadius: 8, fontWeight: 600, fontSize: 13, cursor: "pointer" }}>
                  Cancel
                </button>
                <button
                  onClick={() => deleteTestCase(testsToDelete)}
                  style={{ padding: "10px 20px", background: "#DC2626", color: "#ffffff", border: "none", borderRadius: 8, fontWeight: 700, fontSize: 13, cursor: "pointer" }}>
                  Delete
                </button>
              </div>
            </div>
          </div>
        )}
        
      </div>
    );
  };

  const renderExecutePage = () => {
    // Helper function to map category ID to NAME
    const getCategoryName = (catId) => {
      if (!catId) return 'General';
      const testType = TEST_TYPES.find(t => t.id === catId || t.name === catId);
      return testType ? testType.name : catId;
    };
    
    // 🔥 ENTERPRISE WORKFLOW: Only show APPROVED tests for execution
    const approvedTests = generatedTests.filter(test => test.status === "Approved");
    
    // Show warning if no approved tests
    if (generatedTests.length > 0 && approvedTests.length === 0) {
      return (
        <div style={{ flex: 1, display: "flex", alignItems: "center", justifyContent: "center", flexDirection: "column", gap: 16, padding: 32 }}>
          <div style={{ fontSize: 80 }}>⚠️</div>
          <div style={{ fontSize: 22, fontWeight: 800, color: "#DC2626", textAlign: "center" }}>No Approved Tests</div>
          <div style={{ fontSize: 14, color: "#6B7280", textAlign: "center", maxWidth: 500, lineHeight: 1.6 }}>
            You have <strong>{generatedTests.length}</strong> generated test case(s), but none are approved for execution.
            <br/><br/>
            Enterprise best practice requires human review and approval before execution.
          </div>
          <div style={{ marginTop: 12, display: "flex", gap: 12 }}>
            <button
              onClick={() => setActivePage("review")}
              style={{ padding: "12px 24px", background: "linear-gradient(135deg, #8B5CF6 0%, #7C3AED 100%)", color: "#ffffff", border: "none", borderRadius: 8, fontWeight: 700, fontSize: 14, cursor: "pointer", boxShadow: "0 4px 12px rgba(139,92,246,0.3)" }}>
              📋 Review & Approve Tests
            </button>
          </div>
          <div style={{ marginTop: 24, padding: "16px 20px", background: "#EFF6FF", border: "1px solid #BFDBFE", borderRadius: 10, maxWidth: 600 }}>
            <div style={{ fontSize: 13, color: "#1E40AF", fontWeight: 600, marginBottom: 8 }}>💡 Why Approval is Required:</div>
            <ul style={{ margin: 0, paddingLeft: 20, fontSize: 12, color: "#1E3A8A", lineHeight: 1.7 }}>
              <li>AI may generate duplicate or irrelevant tests</li>
              <li>Business users may want to add custom test cases</li>
              <li>Quality assurance requires human oversight</li>
              <li>Execution should only run on approved test cases</li>
            </ul>
          </div>
        </div>
      );
    }

    // 🔥 ENTERPRISE WORKFLOW: Transform only APPROVED tests to match display structure
    const transformedGeneratedTests = approvedTests.map((test, idx) => {
      // Generate steps based on test type
      const steps = [
        `1. Set up test environment for ${test.type || 'test'}`,
        `2. Execute ${typeof test.checks === 'number' ? test.checks : 'validation'} checks`,
        `3. Validate results against expected behavior`,
        `4. Document findings and generate report`
      ].join('\n');
      
      return {
        id: test.id || `AI-${idx + 1}`,
        title: getCategoryName(test.category) || test.type || "AI Generated Test",
        description: test.prompt || "AI-generated test case based on selected test types",
        testType: getCategoryName(test.category) || test.type || "AI-Generated",
        categories: [getCategoryName(test.category) || test.type || "AI-Generated"], // 🔥 FIXED: Map to category NAME
        priority: "High",
        severity: "High",
        steps: steps,
        sampleData: test.prompt || "Generated from user prompt and selected test types",
        expectedResult: `Test should execute ${typeof test.checks === 'number' ? test.checks : 'all'} validation checks successfully with no failures`,
        tags: [`#ai-generated`, `#${(test.type || 'test').toLowerCase().replace(/\s+/g, '-')}`],
        preconditions: "User logged into system",
        automationFeasible: "Yes"
      };
    });
    
    // Transform detailed test cases to match display format
    const transformedDetailedTests = detailedTestCases.map((test, idx) => ({
      id: test.id || `DT-${idx + 1}`,
      title: test.scenario || "Detailed Test Scenario",
      description: `${test.checklistItem || ''} - ${test.testType} test case`,
      testType: getCategoryName(test.category) || "Detailed", // 🔥 FIXED: Map to category NAME
      categories: [getCategoryName(test.category) || "Detailed"], // 🔥 FIXED: Map to category NAME
      priority: test.priority || "High",
      severity: test.severity || (test.testType === "Positive" ? "Medium" : "High"),
      steps: test.steps || "No steps provided",
      sampleData: test.sampleData || "No sample data",
      expectedResult: test.expectedResult || "No expected result",
      tags: [`#ai-detailed`, `#${test.testType?.toLowerCase() || 'test'}`, `#${(test.category || 'test').toLowerCase().replace(/\s+/g, '-')}`],
      preconditions: test.preconditions || "User logged into system",
      automationFeasible: "Yes"
    }));
    
    // Combine both types of generated tests
    const allGeneratedTests = [...transformedGeneratedTests, ...transformedDetailedTests];
    
    // Determine which tests to display based on active category
    const displayTests = activeTestCategory === "ai-generated" ? allGeneratedTests : TEST_CASES;
    
    logger.log(`📊 Execute page - generatedTests: ${generatedTests.length}, detailedTests: ${detailedTestCases.length}, activeCategory: ${activeTestCategory}, displayTests: ${displayTests.length}`);
    
    // Calculate metrics
    const totalTests = displayTests.length;
    const criticalCount = displayTests.filter(t => t.priority === "Critical").length;
    const highCount = displayTests.filter(t => t.priority === "High").length;
    const mediumCount = displayTests.filter(t => t.priority === "Medium").length;
    const lowCount = displayTests.filter(t => t.priority === "Low").length;
    const categories = [...new Set(displayTests.flatMap(t => t.categories || []))].length;

    // Filter tests
    let filteredTests = displayTests;
    if (filterPriority !== "All") {
      filteredTests = filteredTests.filter(t => t.priority === filterPriority);
    }
    if (filterCategory !== "All") {
      filteredTests = filteredTests.filter(t => t.testType === filterCategory);
    }
    if (searchTests) {
      filteredTests = filteredTests.filter(t => 
        t.title.toLowerCase().includes(searchTests.toLowerCase()) ||
        t.description.toLowerCase().includes(searchTests.toLowerCase()) ||
        t.id.toLowerCase().includes(searchTests.toLowerCase())
      );
    }

    const selectedCount = Object.values(selectedTests).filter(Boolean).length;

    const handleSelectAll = () => {
      if (selectAllTests) {
        setSelectedTests({});
        setSelectAllTests(false);
      } else {
        const all = {};
        filteredTests.forEach(t => { all[t.id] = true; });
        setSelectedTests(all);
        setSelectAllTests(true);
      }
    };

    const toggleTest = (id) => {
      setSelectedTests(p => {
        const next = { ...p, [id]: !p[id] };
        setSelectAllTests(filteredTests.every(t => next[t.id]));
        return next;
      });
    };

    return (
      <div>
        {/* Metrics Cards */}
        <div style={{ display: "grid", gridTemplateColumns: "repeat(6, 1fr)", gap: 12, marginBottom: 20 }}>
          <div style={{ background: "#ffffff", borderRadius: 8, padding: "16px", boxShadow: "0 1px 3px rgba(0,0,0,0.06)" }}>
            <div style={{ fontSize: 11, color: "#6b7280", marginBottom: 4, display: "flex", alignItems: "center", gap: 6 }}>
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#6b7280" strokeWidth="2"><rect x="3" y="3" width="18" height="18" rx="2"/><line x1="9" y1="9" x2="15" y2="9"/><line x1="9" y1="15" x2="15" y2="15"/></svg>
              Total Tests
            </div>
            <div style={{ fontSize: 32, fontWeight: 700, color: "#3b82f6" }}>{totalTests}</div>
          </div>

          <div style={{ background: "#ffffff", borderRadius: 8, padding: "16px", boxShadow: "0 1px 3px rgba(0,0,0,0.06)" }}>
            <div style={{ fontSize: 11, color: "#6b7280", marginBottom: 4, display: "flex", alignItems: "center", gap: 6 }}>
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#dc2626" strokeWidth="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
              Critical
            </div>
            <div style={{ fontSize: 32, fontWeight: 700, color: "#dc2626" }}>{criticalCount}</div>
          </div>

          <div style={{ background: "#ffffff", borderRadius: 8, padding: "16px", boxShadow: "0 1px 3px rgba(0,0,0,0.06)" }}>
            <div style={{ fontSize: 11, color: "#6b7280", marginBottom: 4, display: "flex", alignItems: "center", gap: 6 }}>
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#d97706" strokeWidth="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
              High Priority
            </div>
            <div style={{ fontSize: 32, fontWeight: 700, color: "#d97706" }}>{highCount}</div>
          </div>

          <div style={{ background: "#ffffff", borderRadius: 8, padding: "16px", boxShadow: "0 1px 3px rgba(0,0,0,0.06)" }}>
            <div style={{ fontSize: 11, color: "#6b7280", marginBottom: 4, display: "flex", alignItems: "center", gap: 6 }}>
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#ca8a04" strokeWidth="2"><circle cx="12" cy="12" r="10"/></svg>
              Medium
            </div>
            <div style={{ fontSize: 32, fontWeight: 700, color: "#ca8a04" }}>{mediumCount}</div>
          </div>

          <div style={{ background: "#ffffff", borderRadius: 8, padding: "16px", boxShadow: "0 1px 3px rgba(0,0,0,0.06)" }}>
            <div style={{ fontSize: 11, color: "#6b7280", marginBottom: 4, display: "flex", alignItems: "center", gap: 6 }}>
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#2563eb" strokeWidth="2"><circle cx="12" cy="12" r="10"/></svg>
              Low Priority
            </div>
            <div style={{ fontSize: 32, fontWeight: 700, color: "#2563eb" }}>{lowCount}</div>
          </div>

          <div style={{ background: "#ffffff", borderRadius: 8, padding: "16px", boxShadow: "0 1px 3px rgba(0,0,0,0.06)" }}>
            <div style={{ fontSize: 11, color: "#6b7280", marginBottom: 4, display: "flex", alignItems: "center", gap: 6 }}>
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#2563eb" strokeWidth="2"><rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/></svg>
              Categories
            </div>
            <div style={{ fontSize: 32, fontWeight: 700, color: "#2563eb" }}>{categories}</div>
          </div>
        </div>

        {/* Main Content Card */}
        <div style={{ background: "#ffffff", borderRadius: 10, boxShadow: "0 1px 4px rgba(0,0,0,0.07)" }}>
          {/* Tabs & Search */}
          <div style={{ padding: "16px 20px", borderBottom: "1px solid #e8ecf0" }}>
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 12 }}>
              <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
                <button 
                  onClick={() => setActiveTestCategory("ai-generated")}
                  style={{ 
                    padding: "6px 14px", 
                    borderRadius: 5, 
                    border: activeTestCategory === "ai-generated" ? "1px solid #2563eb" : "1px solid #e8ecf0", 
                    background: activeTestCategory === "ai-generated" ? "#dbeafe" : "#f9fafb", 
                    fontSize: 12, 
                    fontWeight: 600, 
                    color: activeTestCategory === "ai-generated" ? "#1d4ed8" : "#4b5563", 
                    display: "flex", 
                    alignItems: "center", 
                    gap: 6,
                    cursor: "pointer"
                  }}>
                  <svg width="12" height="12" viewBox="0 0 24 24" fill={activeTestCategory === "ai-generated" ? "#2563eb" : "#6b7280"}><path d="M13 2L3 14h8v8l10-12h-8z"/></svg>
                  AI-Generated ({generatedTests.length + detailedTestCases.length})
                </button>
                <button 
                  onClick={() => setActiveTestCategory("pre-generated")}
                  style={{ 
                    padding: "6px 14px", 
                    borderRadius: 5, 
                    border: activeTestCategory === "pre-generated" ? "1px solid #0078d4" : "1px solid #e8ecf0", 
                    background: activeTestCategory === "pre-generated" ? "#0078d4" : "#f9fafb", 
                    fontSize: 12, 
                    fontWeight: 600, 
                    color: activeTestCategory === "pre-generated" ? "#ffffff" : "#4b5563",
                    cursor: "pointer"
                  }}>
                  Pre-Generated ({TEST_CASES.length})
                </button>
                <div style={{ marginLeft: 8, display: "flex", gap: 4, border: "1px solid #e2e8f0", borderRadius: 6, padding: 2 }}>
                  <button onClick={() => setViewMode("table")} style={{ padding: "6px 12px", borderRadius: 4, border: "none", background: viewMode === "table" ? "#3b82f6" : "transparent", color: viewMode === "table" ? "#ffffff" : "#6b7280", fontSize: 11, fontWeight: 600, cursor: "pointer", display: "flex", alignItems: "center", gap: 4 }}>
                    <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/></svg>
                    Table
                  </button>
                  <button onClick={() => setViewMode("card")} style={{ padding: "6px 12px", borderRadius: 4, border: "none", background: viewMode === "card" ? "#3b82f6" : "transparent", color: viewMode === "card" ? "#ffffff" : "#6b7280", fontSize: 11, fontWeight: 600, cursor: "pointer", display: "flex", alignItems: "center", gap: 4 }}>
                    <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><rect x="3" y="3" width="18" height="6"/><rect x="3" y="11" width="18" height="6"/><rect x="3" y="19" width="18" height="2"/></svg>
                    Card
                  </button>
                </div>
              </div>

              <div style={{ display: "flex", gap: 10, alignItems: "center" }}>
                <div style={{ display: "flex", alignItems: "center", gap: 8, border: "1px solid #e2e8f0", borderRadius: 6, padding: "7px 12px", background: "#ffffff", width: 280 }}>
                  <IcSearch />
                  <input type="text" placeholder="Search test cases..." value={searchTests} onChange={e => setSearchTests(e.target.value)} style={{ border: "none", outline: "none", flex: 1, fontSize: 13, fontFamily: "inherit", background: "transparent" }}/>
                </div>
                <select style={{ padding: "7px 12px", borderRadius: 6, border: "1px solid #e2e8f0", fontSize: 12, fontWeight: 500, color: "#4b5563", cursor: "pointer", background: "#ffffff" }}>
                  <option>🔄 Default Order</option>
                </select>
                <div style={{ padding: "6px 12px", borderRadius: 5, border: "1px solid #10b981", background: "#f0fdf4", fontSize: 11, fontWeight: 600, color: "#059669" }}>
                  ✅ {categories} Categories - {filteredTests.length} Tests
                </div>
              </div>
            </div>
          </div>

          {/* Filters */}
          <div style={{ padding: "14px 20px", borderBottom: "1px solid #e8ecf0", display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
            <span style={{ fontSize: 11, fontWeight: 700, color: "#6b7280", letterSpacing: 0.5 }}>FILTERS:</span>
            {["All", "Critical", "High", "Medium", "Low"].map(p => (
              <button key={p} onClick={() => setFilterPriority(p)} style={{ padding: "5px 12px", borderRadius: 5, border: filterPriority === p ? "1px solid #3b82f6" : "1px solid #e8ecf0", background: filterPriority === p ? "#eff6ff" : "#ffffff", fontSize: 12, fontWeight: 500, color: filterPriority === p ? "#3b82f6" : "#4b5563", cursor: "pointer" }}>{p}</button>
            ))}
            {["Functional RAG", "Data Source Validation", "Access Control (RBAC)", "Negative Testing", "Edge Cases", "Performance", "Security", "Observability", "Vague Query Detection", "AI Quality Validation", "Agent Behavior", "Prompt Injection Attacks", "Hallucination Tests"].map(cat => (
              <button key={cat} onClick={() => setFilterCategory(cat === filterCategory ? "All" : cat)} style={{ padding: "5px 12px", borderRadius: 5, border: filterCategory === cat ? "1px solid #3b82f6" : "1px solid #e8ecf0", background: filterCategory === cat ? "#eff6ff" : "#ffffff", fontSize: 12, fontWeight: 500, color: filterCategory === cat ? "#3b82f6" : "#4b5563", cursor: "pointer" }}>{cat}</button>
            ))}
            <button onClick={() => exportCatalogTestsToCSV(filteredTests)} style={{ padding: "5px 14px", borderRadius: 5, border: "1px solid #10b981", background: "#10b981", fontSize: 11, fontWeight: 700, color: "#ffffff", cursor: "pointer", marginLeft: "auto" }}>
              ↓ EXPORT CSV ({filteredTests.length})
            </button>
          </div>

          {/* Bulk Actions */}
          <div style={{ padding: "12px 20px", background: "#f0f9ff", borderBottom: "1px solid #bfdbfe", display: "flex", alignItems: "center", justifyContent: "space-between" }}>
            <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
              <input type="checkbox" checked={selectAllTests} onChange={handleSelectAll} style={{ width: 16, height: 16, cursor: "pointer" }} />
              <span style={{ fontSize: 13, fontWeight: 500, color: "#1e40af" }}>Select All ({selectedCount} / {filteredTests.length} selected)</span>
            </div>
            <div style={{ display: "flex", gap: 10 }}>
              <button 
                onClick={() => selectedCount > 0 && executeTests()} 
                disabled={selectedCount === 0 || executionStatus === "running"}
                style={{ 
                  padding: "8px 20px", 
                  borderRadius: 6, 
                  border: "none", 
                  background: selectedCount > 0 && executionStatus !== "running" ? "#0078d4" : "#d1d5db", 
                  color: "#ffffff", 
                  fontWeight: 700, 
                  fontSize: 13, 
                  cursor: selectedCount > 0 && executionStatus !== "running" ? "pointer" : "not-allowed", 
                  display: "flex", 
                  alignItems: "center", 
                  gap: 6 
                }}
              >
                {executionStatus === "running" ? (
                  <>⏳ Executing...</>
                ) : (
                  <>▶ Run {selectedCount} Tests</>
                )}
              </button>
              {executionResults.length > 0 && (
                <button 
                  onClick={downloadExecutionReport}
                  style={{ 
                    padding: "8px 20px", 
                    borderRadius: 6, 
                    border: "1px solid #10b981", 
                    background: "#10b981", 
                    color: "#ffffff", 
                    fontWeight: 700, 
                    fontSize: 13, 
                    cursor: "pointer", 
                    display: "flex", 
                    alignItems: "center", 
                    gap: 6 
                  }}
                >
                  📥 Download Report
                </button>
              )}
            </div>
          </div>

          {/* Test Cases List */}
          {viewMode === "table" ? (
            <div style={{ overflowX: "auto", overflowY: "auto", maxHeight: "calc(100vh - 400px)", border: "1px solid #e5e7eb", borderRadius: 8 }}>
              <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 12 }}>
                <thead style={{ background: "#f9fafb", position: "sticky", top: 0, zIndex: 10, boxShadow: "0 1px 2px rgba(0,0,0,0.05)" }}>
                  <tr>
                    <th style={{ padding: "14px 16px", textAlign: "left", borderBottom: "2px solid #d1d5db", color: "#111827", fontWeight: 700, fontSize: 11, textTransform: "uppercase", letterSpacing: 0.5, width: "7%", position: "sticky", left: 0, background: "#f9fafb", zIndex: 11 }}>TC ID</th>
                    <th style={{ padding: "14px 16px", textAlign: "left", borderBottom: "2px solid #d1d5db", color: "#111827", fontWeight: 700, fontSize: 11, textTransform: "uppercase", letterSpacing: 0.5, width: "20%" }}>Title</th>
                    <th style={{ padding: "14px 16px", textAlign: "left", borderBottom: "2px solid #d1d5db", color: "#111827", fontWeight: 700, fontSize: 11, textTransform: "uppercase", letterSpacing: 0.5, width: "12%" }}>Category</th>
                    <th style={{ padding: "14px 16px", textAlign: "left", borderBottom: "2px solid #d1d5db", color: "#111827", fontWeight: 700, fontSize: 11, textTransform: "uppercase", letterSpacing: 0.5, width: "6%" }}>Priority</th>
                    <th style={{ padding: "14px 16px", textAlign: "left", borderBottom: "2px solid #d1d5db", color: "#111827", fontWeight: 700, fontSize: 11, textTransform: "uppercase", letterSpacing: 0.5, width: "6%" }}>Severity</th>
                    <th style={{ padding: "14px 16px", textAlign: "left", borderBottom: "2px solid #d1d5db", color: "#111827", fontWeight: 700, fontSize: 11, textTransform: "uppercase", letterSpacing: 0.5, width: "18%" }}>Test Steps</th>
                    <th style={{ padding: "14px 16px", textAlign: "left", borderBottom: "2px solid #d1d5db", color: "#111827", fontWeight: 700, fontSize: 11, textTransform: "uppercase", letterSpacing: 0.5, width: "12%" }}>Sample Data</th>
                    <th style={{ padding: "14px 16px", textAlign: "left", borderBottom: "2px solid #d1d5db", color: "#111827", fontWeight: 700, fontSize: 11, textTransform: "uppercase", letterSpacing: 0.5, width: "12%" }}>Test Data</th>
                    <th style={{ padding: "14px 16px", textAlign: "left", borderBottom: "2px solid #d1d5db", color: "#111827", fontWeight: 700, fontSize: 11, textTransform: "uppercase", letterSpacing: 0.5, width: "15%" }}>Expected Result</th>
                    <th style={{ padding: "14px 16px", textAlign: "center", borderBottom: "2px solid #d1d5db", color: "#111827", fontWeight: 700, fontSize: 11, textTransform: "uppercase", letterSpacing: 0.5, width: "4%" }}>Auto</th>
                  </tr>
                </thead>
                <tbody>
                  {filteredTests.map((test, idx) => {
                    const priorityStyle = PRIORITY_COLORS[test.priority] || PRIORITY_COLORS.Medium;
                    const severityColor = {
                      High: { bg: "#fee2e2", color: "#dc2626" },
                      Medium: { bg: "#fef3c7", color: "#d97706" },
                      Low: { bg: "#dbeafe", color: "#2563eb" }
                    }[test.severity] || { bg: "#f3f4f6", color: "#6b7280" };
                    
                    return (
                      <tr 
                        key={test.id} 
                        style={{ 
                          background: idx % 2 === 0 ? "#ffffff" : "#f9fafb",
                          transition: "background 0.15s",
                          cursor: "pointer"
                        }}
                        onMouseEnter={(e) => e.currentTarget.style.background = "#f0f9ff"}
                        onMouseLeave={(e) => e.currentTarget.style.background = idx % 2 === 0 ? "#ffffff" : "#f9fafb"}
                        onClick={() => setTestDetailModal(test.id)}
                      >
                        <td style={{ padding: "12px 16px", borderBottom: "1px solid #e5e7eb", color: "#3b82f6", fontWeight: 700, fontSize: 11, fontFamily: "monospace", position: "sticky", left: 0, background: idx % 2 === 0 ? "#ffffff" : "#f9fafb" }}>
                          {test.id}
                        </td>
                        <td style={{ padding: "12px 16px", borderBottom: "1px solid #e5e7eb", color: "#111827", fontWeight: 600, fontSize: 11.5, lineHeight: 1.5 }}>
                          {test.title}
                        </td>
                        <td style={{ padding: "12px 16px", borderBottom: "1px solid #e5e7eb" }}>
                          <div style={{ display: "flex", flexWrap: "wrap", gap: 4 }}>
                            {test.categories.map((cat, i) => (
                              <span key={i} style={{ padding: "3px 8px", borderRadius: 4, background: "#eff6ff", border: "1px solid #bfdbfe", fontSize: 10.5, fontWeight: 600, color: "#1e40af", whiteSpace: "nowrap" }}>
                                {cat}
                              </span>
                            ))}
                          </div>
                        </td>
                        <td style={{ padding: "12px 16px", borderBottom: "1px solid #e5e7eb" }}>
                          <span style={{ 
                            padding: "4px 10px", 
                            borderRadius: 4, 
                            background: priorityStyle.bg, 
                            border: `1px solid ${priorityStyle.border}`, 
                            fontSize: 10.5, 
                            fontWeight: 700, 
                            color: priorityStyle.color,
                            whiteSpace: "nowrap",
                            display: "inline-block"
                          }}>
                            {test.priority}
                          </span>
                        </td>
                        <td style={{ padding: "12px 16px", borderBottom: "1px solid #e5e7eb" }}>
                          <span style={{ 
                            padding: "4px 10px", 
                            borderRadius: 4, 
                            background: severityColor.bg, 
                            color: severityColor.color,
                            fontSize: 10.5, 
                            fontWeight: 700,
                            whiteSpace: "nowrap",
                            display: "inline-block"
                          }}>
                            {test.severity}
                          </span>
                        </td>
                        <td style={{ padding: "12px 16px", borderBottom: "1px solid #e5e7eb", color: "#4b5563", fontSize: 11, lineHeight: 1.6, maxWidth: 300 }}>
                          <div style={{ 
                            whiteSpace: "pre-wrap", 
                            overflow: "hidden", 
                            textOverflow: "ellipsis",
                            display: "-webkit-box",
                            WebkitLineClamp: 3,
                            WebkitBoxOrient: "vertical"
                          }}>
                            {test.steps}
                          </div>
                        </td>
                        <td style={{ padding: "12px 16px", borderBottom: "1px solid #e5e7eb", color: "#6b7280", fontSize: 11, fontStyle: "italic", lineHeight: 1.5, maxWidth: 200 }}>
                          <div style={{ 
                            overflow: "hidden", 
                            textOverflow: "ellipsis",
                            display: "-webkit-box",
                            WebkitLineClamp: 2,
                            WebkitBoxOrient: "vertical"
                          }}>
                            {test.sampleData || "N/A"}
                          </div>
                        </td>
                        <td style={{ padding: "12px 16px", borderBottom: "1px solid #e5e7eb" }} onClick={(e) => e.stopPropagation()}>
                          <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
                            <div style={{ 
                              color: "#374151", 
                              fontSize: 11, 
                              fontWeight: 500, 
                              lineHeight: 1.5,
                              maxHeight: "60px",
                              overflow: "auto",
                              padding: "6px 10px",
                              background: "#f9fafb",
                              borderRadius: 6,
                              border: "1px solid #e5e7eb"
                            }}>
                              {test.test_data || test.sample_data || test.sampleData || "No test data available"}
                            </div>
                            <button
                              onClick={(e) => {
                                e.stopPropagation();
                                console.log('🎯 Execute Validation Page - Variance button clicked');
                                console.log('🔍 Test object:', test);
                                console.log('🔍 Test data fields:', {
                                  test_data: test.test_data,
                                  sample_data: test.sample_data,
                                  sample_test_data: test.sample_test_data,
                                  sampleData: test.sampleData
                                });
                                setCurrentTestForVariance(test);
                                setQueryVariants(test.query_variants || []);
                                setVarianceModalOpen(true);
                              }}
                              style={{
                                padding: "6px 12px",
                                background: "linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)",
                                color: "#ffffff",
                                border: "none",
                                borderRadius: 6,
                                fontSize: 10.5,
                                fontWeight: 600,
                                cursor: "pointer",
                                transition: "all 0.2s",
                                boxShadow: "0 2px 4px rgba(59, 130, 246, 0.3)",
                                display: "flex",
                                alignItems: "center",
                                gap: 6,
                                justifyContent: "center"
                              }}
                              onMouseEnter={(e) => {
                                e.target.style.transform = "translateY(-1px)";
                                e.target.style.boxShadow = "0 4px 8px rgba(59, 130, 246, 0.4)";
                              }}
                              onMouseLeave={(e) => {
                                e.target.style.transform = "translateY(0)";
                                e.target.style.boxShadow = "0 2px 4px rgba(59, 130, 246, 0.3)";
                              }}
                            >
                              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                                <circle cx="12" cy="12" r="10"/>
                                <path d="M12 6v6l4 2"/>
                              </svg>
                              Generate Variance
                            </button>
                          </div>
                        </td>
                        <td style={{ padding: "12px 16px", borderBottom: "1px solid #e5e7eb", color: "#059669", fontSize: 11, fontWeight: 500, lineHeight: 1.5, maxWidth: 250 }}>
                          <div style={{ 
                            overflow: "hidden", 
                            textOverflow: "ellipsis",
                            display: "-webkit-box",
                            WebkitLineClamp: 3,
                            WebkitBoxOrient: "vertical"
                          }}>
                            {test.expectedResult}
                          </div>
                        </td>
                        <td style={{ padding: "12px 16px", borderBottom: "1px solid #e5e7eb", textAlign: "center" }}>
                          {test.automationFeasible === "Yes" ? (
                            <span style={{ fontSize: 16, color: "#10b981" }}>✓</span>
                          ) : (
                            <span style={{ fontSize: 16, color: "#ef4444" }}>✗</span>
                          )}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          ) : (
          <div style={{ padding: "4px 0", maxHeight: 600, overflowY: "auto" }}>
            {filteredTests.map((test, idx) => {
              const isSel = !!selectedTests[test.id];
              const isLast = idx === filteredTests.length - 1;
              const priorityStyle = PRIORITY_COLORS[test.priority];
              
              return (
                <div key={test.id} style={{ padding: "16px 20px", borderBottom: isLast ? "none" : "1px solid #f5f7fa", background: isSel ? "#f0f9ff" : "#ffffff", transition: "background 0.1s" }}>
                  <div style={{ display: "flex", gap: 14 }}>
                    <input type="checkbox" checked={isSel} onChange={() => toggleTest(test.id)} style={{ width: 16, height: 16, marginTop: 2, cursor: "pointer", flexShrink: 0 }} />
                    
                    <div style={{ flex: 1 }}>
                      {/* Header Row */}
                      <div style={{ display: "flex", alignItems: "flex-start", justifyContent: "space-between", marginBottom: 8 }}>
                        <div style={{ display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
                          <span style={{ padding: "3px 8px", borderRadius: 4, background: "#eff6ff", border: "1px solid #bfdbfe", fontSize: 11, fontWeight: 700, color: "#1e40af", fontFamily: "monospace" }}>{test.id}</span>
                          {test.categories.map(cat => (
                            <span key={cat} style={{ padding: "3px 8px", borderRadius: 4, background: "#f3f4f6", border: "1px solid #d1d5db", fontSize: 11, fontWeight: 600, color: "#4b5563" }}>{cat}</span>
                          ))}
                        </div>
                        <div style={{ padding: "4px 10px", borderRadius: 4, background: priorityStyle.bg, border: `1px solid ${priorityStyle.border}`, fontSize: 11, fontWeight: 700, color: priorityStyle.color }}>● {test.priority.toUpperCase()}</div>
                      </div>

                      {/* Title & Description */}
                      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 6 }}>
                        <div style={{ fontWeight: 700, fontSize: 14, color: "#1a1a2e", flex: 1 }}>{test.title}</div>
                        <button onClick={() => setTestDetailModal(test.id)} style={{ padding: "6px 14px", borderRadius: 5, border: "1px solid #3b82f6", background: "#eff6ff", color: "#3b82f6", fontSize: 11, fontWeight: 600, cursor: "pointer", flexShrink: 0, transition: "all 0.2s" }}>
                          📋 View Details
                        </button>
                      </div>
                      <div style={{ fontSize: 12.5, color: "#6b7280", fontStyle: "italic", lineHeight: 1.5, marginBottom: 10 }}>{test.description}</div>

                      {/* Expected Result */}
                      <div style={{ padding: "10px 12px", background: "#f0fdf4", border: "1px solid #bbf7d0", borderRadius: 6, marginBottom: 8 }}>
                        <div style={{ fontSize: 11, fontWeight: 700, color: "#15803d", letterSpacing: 0.3 }}>{test.expectedResult}</div>
                      </div>

                      {/* Tags */}
                      <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                        {test.tags.map(tag => (
                          <span key={tag} style={{ padding: "3px 8px", borderRadius: 4, background: "#f9fafb", border: "1px solid #e8ecf0", fontSize: 11, fontWeight: 500, color: "#6b7280" }}>{tag}</span>
                        ))}
                      </div>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
          )}
        </div>
      </div>
    );
  };

  // 🤖 Verification Chatbot Functions
  const sendChatMessage = async () => {
    if (!chatInput.trim() || chatLoading) return;
    
    const userMessage = chatInput.trim();
    console.log('[CHATBOT] 📤 Sending message:', userMessage);
    setChatInput("");
    
    // Add user message to chat
    const updatedMessages = [...chatMessages, { role: 'user', content: userMessage }];
    console.log('[CHATBOT] 📝 Messages array before API call:', updatedMessages.length, 'messages');
    setChatMessages(updatedMessages);
    setChatLoading(true);
    
    try {
      // Prepare data source configuration
      let dataSourceConfig = {
        source_type: activeSource,
        source_status: sourceStatuses[activeSource]?.status || 'unknown'
      };
      
      // Add source-specific configuration
      if (activeSource === 'sharepoint') {
        dataSourceConfig.config = {
          site_url: sharePointSiteUrl,
          library_path: sharePointLibraryPath,
          selected_files: Array.from(selectedSharePointFiles),
          selected_folders: Array.from(selectedSharePointFolders)
        };
      } else if (activeSource === 'jira') {
        if (jiraConnectionType === 'azure') {
          dataSourceConfig.config = {
            connection_type: 'azure',
            search_url: azureSearchUrl,
            index_name: azureIndexName
          };
        } else {
          dataSourceConfig.config = {
            connection_type: 'direct',
            jira_url: jiraUrl,
            email: jiraEmail
          };
        }
      } else if (activeSource === 'github') {
        dataSourceConfig.config = {
          username: githubUsername,
          repo: githubRepo,
          branch: githubBranch,
          path: githubPath
        };
      } else if (activeSource === 'azure') {
        dataSourceConfig.config = {
          organization: azureDevOpsOrg,
          project: azureDevOpsProject
        };
      }
      
      const response = await fetch(`${externalChatbotUrl}/api/verification-chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: userMessage,
          execution_results: executionResults,
          conversation_history: updatedMessages.slice(-10), // Last 10 messages
          data_source: dataSourceConfig
        })
      });
      
      console.log('[CHATBOT] ✅ Response status:', response.status);
      const result = await response.json();
      console.log('[CHATBOT] Response:', result.success ? '✅ Success' : '❌ Error', result);
      
      if (result.success) {
        console.log('[CHATBOT] 💬 Adding assistant response, length:', result.response.length);
        setChatMessages([...updatedMessages, { role: 'assistant', content: result.response }]);
      } else {
        setChatMessages([...updatedMessages, { 
          role: 'assistant', 
          content: `Error: ${result.error || 'Failed to get response'}` 
        }]);
      }
    } catch (error) {
      console.error('[CHATBOT ERROR]', error);
      setChatMessages([...updatedMessages, { 
        role: 'assistant', 
        content: 'Sorry, I encountered an error. Please ensure the backend server is running.' 
      }]);
    } finally {
      setChatLoading(false);
    }
  };

  // Render full-page chatbot interface
  const renderChatbotPage = () => {
    console.log('[CHATBOT RENDER] Page render - Messages:', chatMessages.length, 'Loading:', chatLoading, 'Connection:', chatbotConnectionStatus);
    
    return (
      <div style={{ background: "#FFFFFF", borderRadius: 16, padding: "0", height: "calc(100vh - 120px)", boxShadow: "0 2px 8px rgba(0,0,0,0.06), 0 1px 3px rgba(0,0,0,0.04)", border: "1px solid #E5E7EB", display: "flex", flexDirection: "column" }}>
        {/* Header */}
        <div style={{ padding: "24px 26px", borderBottom: "2px solid #e5e7eb", background: "linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%)" }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <div>
              <h2 style={{ margin: "0 0 6px", fontSize: 20, fontWeight: 700, color: "#1a1a2e", display: "flex", alignItems: "center", gap: 10 }}>
                🤖 Verification Assistant
              </h2>
              <p style={{ margin: "0 0 8px", fontSize: 13, color: "#718096" }}>
                AI-powered test analysis and debugging support • Powered by Ollama phi3
              </p>
              {/* Knowledge Source Indicator */}
              <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                <div style={{ 
                  padding: "4px 10px", 
                  borderRadius: 5, 
                  background: sourceStatuses[activeSource]?.status === 'connected' ? '#eff6ff' : '#f3f4f6',
                  border: `1px solid ${sourceStatuses[activeSource]?.status === 'connected' ? '#3b82f6' : '#d1d5db'}`,
                  fontSize: 11,
                  fontWeight: 600,
                  color: sourceStatuses[activeSource]?.status === 'connected' ? '#1e40af' : '#6b7280',
                  display: "flex",
                  alignItems: "center",
                  gap: 6
                }}>
                  <span>📚</span>
                  <span>
                    {activeSource === 'sharepoint' ? 'SharePoint' : 
                     activeSource === 'jira' ? 'Jira' : 
                     activeSource === 'github' ? 'GitHub' : 
                     activeSource === 'azure' ? 'Azure DevOps' : 'No Source'}
                  </span>
                  {sourceStatuses[activeSource]?.status === 'connected' ? (
                    <span style={{ color: '#10b981' }}>✓</span>
                  ) : (
                    <span style={{ color: '#ef4444' }}>○</span>
                  )}
                </div>
                {sourceStatuses[activeSource]?.status === 'connected' && (
                  <span style={{ fontSize: 11, color: '#10b981', fontWeight: 600 }}>
                    Using as knowledge source
                  </span>
                )}
                {sourceStatuses[activeSource]?.status !== 'connected' && (
                  <span style={{ fontSize: 11, color: '#6b7280', fontStyle: "italic" }}>
                    Connect in Data Sources to use as reference
                  </span>
                )}
              </div>
            </div>
            <div style={{ display: "flex", gap: 10, alignItems: "center" }}>
              <div style={{ 
                padding: "6px 14px", 
                borderRadius: 6, 
                background: chatbotConnectionStatus === 'connected' ? '#f0fff4' : chatbotConnectionStatus === 'testing' ? '#fef3c7' : '#fef2f2',
                border: `2px solid ${chatbotConnectionStatus === 'connected' ? '#10b981' : chatbotConnectionStatus === 'testing' ? '#fbbf24' : '#dc2626'}`,
                fontSize: 12,
                fontWeight: 700,
                color: chatbotConnectionStatus === 'connected' ? '#059669' : chatbotConnectionStatus === 'testing' ? '#92400e' : '#dc2626'
              }}>
                {chatbotConnectionStatus === 'connected' ? '✅ Connected' : chatbotConnectionStatus === 'testing' ? '⏳ Testing...' : '❌ Disconnected'}
              </div>
              <button
                onClick={testChatbotConnection}
                disabled={chatbotConnectionStatus === 'testing'}
                style={{
                  padding: "8px 16px",
                  borderRadius: 6,
                  border: "1px solid #0078d4",
                  background: "#ffffff",
                  color: "#0078d4",
                  fontWeight: 700,
                  fontSize: 13,
                  cursor: chatbotConnectionStatus === 'testing' ? 'not-allowed' : 'pointer',
                  opacity: chatbotConnectionStatus === 'testing' ? 0.6 : 1
                }}
              >
                Test Connection
              </button>
              {chatMessages.length > 0 && (
                <button
                  onClick={() => {setChatMessages([]); setChatInput("");}}
                  style={{
                    padding: "8px 16px",
                    borderRadius: 6,
                    border: "1px solid #dc2626",
                    background: "#ffffff",
                    color: "#dc2626",
                    fontWeight: 700,
                    fontSize: 13,
                    cursor: 'pointer'
                  }}
                >
                  Clear Chat
                </button>
              )}
            </div>
          </div>
        </div>

        {/* Chat Area */}
        <div style={{ flex: 1, overflowY: "auto", padding: "20px 26px", background: "#f9fafb" }}>
          {chatMessages.length === 0 ? (
            <div style={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", height: "100%", textAlign: "center", padding: "40px 20px" }}>
              <div style={{ fontSize: 72, marginBottom: 20 }}>🤖</div>
              <h3 style={{ fontSize: 18, fontWeight: 700, color: "#1a1a2e", marginBottom: 12 }}>Welcome to Verification Assistant</h3>
              <p style={{ fontSize: 14, color: "#6b7280", maxWidth: 600, lineHeight: 1.6, marginBottom: 24 }}>
                I can help you analyze test results, debug failures, suggest improvements, and answer questions about your RAG testing system.
              </p>
              
              {/* Quick Start Tips */}
              <div style={{ textAlign: "left", maxWidth: 700, width: "100%" }}>
                <div style={{ fontWeight: 700, fontSize: 14, color: "#1a1a2e", marginBottom: 12 }}>💡 Try asking:</div>
                <div style={{ display: "grid", gridTemplateColumns: "repeat(2, 1fr)", gap: 12 }}>
                  {[
                    "Why did my tests fail?",
                    "How can I improve test coverage?",
                    "Explain the last execution results",
                    "What patterns do you see in failures?",
                    "Suggest fixes for timeout errors",
                    "Best practices for RAG testing"
                  ].map((suggestion, idx) => (
                    <button
                      key={idx}
                      onClick={() => {setChatInput(suggestion); }}
                      style={{
                        padding: "12px 16px",
                        borderRadius: 8,
                        border: "1px solid #e5e7eb",
                        background: "#ffffff",
                        textAlign: "left",
                        fontSize: 13,
                        color: "#374151",
                        cursor: "pointer",
                        fontWeight: 500,
                        transition: "all 0.2s"
                      }}
                      onMouseEnter={(e) => {
                        e.currentTarget.style.borderColor = "#0078d4";
                        e.currentTarget.style.boxShadow = "0 2px 8px rgba(0, 120, 212, 0.15)";
                      }}
                      onMouseLeave={(e) => {
                        e.currentTarget.style.borderColor = "#e5e7eb";
                        e.currentTarget.style.boxShadow = "none";
                      }}
                    >
                      💬 {suggestion}
                    </button>
                  ))}
                </div>
              </div>
            </div>
          ) : (
            <div style={{ maxWidth: 900, margin: "0 auto" }}>
              {chatMessages.map((msg, idx) => (
                <div key={idx} style={{
                  marginBottom: 20,
                  display: "flex",
                  justifyContent: msg.role === 'user' ? 'flex-end' : 'flex-start',
                  animation: "slideIn 0.3s ease-out"
                }}>
                  <div style={{
                    maxWidth: "75%",
                    padding: "14px 18px",
                    borderRadius: 12,
                    background: msg.role === 'user' ? 'linear-gradient(135deg, #0078d4 0%, #005a9e 100%)' : '#ffffff',
                    color: msg.role === 'user' ? '#ffffff' : '#1a1a2e',
                    fontSize: 14,
                    lineHeight: 1.6,
                    boxShadow: msg.role === 'assistant' ? '0 2px 8px rgba(0, 0, 0, 0.08)' : 'none',
                    whiteSpace: "pre-wrap",
                    wordBreak: "break-word"
                  }}>
                    {msg.role === 'assistant' && <div style={{ fontWeight: 700, fontSize: 12, color: "#0078d4", marginBottom: 8 }}>🤖 Assistant</div>}
                    {msg.content}
                  </div>
                </div>
              ))}
              {chatLoading && (
                <div style={{ display: "flex", alignItems: "center", gap: 10, padding: "14px 18px", background: "#ffffff", borderRadius: 12, width: "fit-content", boxShadow: "0 2px 8px rgba(0, 0, 0, 0.08)" }}>
                  <div style={{ fontWeight: 700, fontSize: 12, color: "#0078d4" }}>🤖 Assistant</div>
                  <div style={{ fontSize: 13, color: "#6b7280" }}>Thinking...</div>
                  <div style={{ display: "flex", gap: 4 }}>
                    <div style={{ width: 8, height: 8, borderRadius: "50%", background: "#0078d4", animation: "bounce 1s infinite" }}/>
                    <div style={{ width: 8, height: 8, borderRadius: "50%", background: "#0078d4", animation: "bounce 1s infinite 0.2s" }}/>
                    <div style={{ width: 8, height: 8, borderRadius: "50%", background: "#0078d4", animation: "bounce 1s infinite 0.4s" }}/>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>

        {/* Input Area */}
        <div style={{ padding: "16px 26px", borderTop: "2px solid #e5e7eb", background: "#ffffff" }}>
          <div style={{ maxWidth: 900, margin: "0 auto", display: "flex", gap: 12 }}>
            <textarea
              value={chatInput}
              onChange={(e) => setChatInput(e.target.value)}
              onKeyPress={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault();
                  sendChatMessage();
                }
              }}
              placeholder="Ask me anything about your tests... (Press Enter to send, Shift+Enter for new line)"
              disabled={chatLoading || chatbotConnectionStatus !== 'connected'}
              style={{
                flex: 1,
                padding: "12px 16px",
                border: "2px solid #e5e7eb",
                borderRadius: 8,
                fontSize: 14,
                outline: "none",
                resize: "none",
                minHeight: 48,
                maxHeight: 120,
                background: chatLoading || chatbotConnectionStatus !== 'connected' ? "#f9fafb" : "#ffffff",
                fontFamily: "inherit"
              }}
              rows={1}
            />
            <button
              onClick={sendChatMessage}
              disabled={!chatInput.trim() || chatLoading || chatbotConnectionStatus !== 'connected'}
              style={{
                padding: "12px 24px",
                background: chatInput.trim() && !chatLoading && chatbotConnectionStatus === 'connected' ? "linear-gradient(135deg, #0078d4 0%, #005a9e 100%)" : "#e5e7eb",
                color: chatInput.trim() && !chatLoading && chatbotConnectionStatus === 'connected' ? "#ffffff" : "#9ca3af",
                border: "none",
                borderRadius: 8,
                fontSize: 14,
                fontWeight: 700,
                cursor: chatInput.trim() && !chatLoading && chatbotConnectionStatus === 'connected' ? "pointer" : "not-allowed",
                boxShadow: chatInput.trim() && !chatLoading && chatbotConnectionStatus === 'connected' ? "0 2px 8px rgba(0, 120, 212, 0.3)" : "none",
                transition: "all 0.2s"
              }}
            >
              {chatLoading ? "Sending..." : "Send"}
            </button>
          </div>
          {chatbotConnectionStatus !== 'connected' && (
            <div style={{ maxWidth: 900, margin: "8px auto 0", fontSize: 12, color: "#dc2626", textAlign: "center" }}>
              ⚠️ Chatbot disconnected. Click "Test Connection" to reconnect.
            </div>
          )}
        </div>
      </div>
    );
  };

  const renderChatbot = () => {
    // No floating button anymore - chatbot is now a dedicated page
    return null;
  };

  const renderResultsPage = () => {
    const passedTests = executionResults.filter(r => r.status === "passed" || r.pass).length;
    const failedTests = executionResults.filter(r => r.status === "failed" || !r.pass).length;
    const totalTests = executionResults.length;
    const avgScore = executionResults.length > 0 ? Math.round(executionResults.reduce((sum, r) => sum + (r.score || 0), 0) / executionResults.length) : 0;
    const passRate = totalTests > 0 ? Math.round((passedTests / totalTests) * 100) : 0;

    return (
      <div style={{ background: "#FFFFFF", borderRadius: 16, padding: "24px 26px 32px", boxShadow: "0 2px 8px rgba(0,0,0,0.06), 0 1px 3px rgba(0,0,0,0.04)", border: "1px solid #E5E7EB" }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 20 }}>
          <div>
            <h2 style={{ margin: "0 0 6px", fontSize: 18, fontWeight: 700, color: "#1a1a2e" }}>📊 Execution Results & Reports</h2>
            <p style={{ margin: 0, fontSize: 12.5, color: "#718096" }}>
              Comprehensive validation results with PASS/FAIL analysis
            </p>
          </div>
          {executionResults.length > 0 && (
            <div style={{ display: "flex", gap: 10 }}>
              <button 
                onClick={downloadExecutionReport}
                style={{ 
                  padding: "10px 20px", 
                  borderRadius: 6, 
                  border: "none",
                  background: "#10b981", 
                  color: "#ffffff", 
                  fontWeight: 700, 
                  fontSize: 13, 
                  cursor: "pointer", 
                  display: "flex", 
                  alignItems: "center", 
                  gap: 6 
                }}
              >
                📥 Download Excel Report
              </button>
              <button 
                onClick={() => setActivePage("execute")}
                style={{ 
                  padding: "10px 20px", 
                  borderRadius: 6, 
                  border: "1px solid #0078d4",
                  background: "#ffffff", 
                  color: "#0078d4", 
                  fontWeight: 700, 
                  fontSize: 13, 
                  cursor: "pointer"
                }}
              >
                ← Back to Tests
              </button>
            </div>
          )}
        </div>

        {executionResults.length === 0 ? (
          <div style={{ textAlign: "center", padding: "60px 20px", background: "#f9fafb", borderRadius: 12, border: "2px dashed #d1d5db" }}>
            <div style={{ fontSize: 48, marginBottom: 16 }}>📊</div>
            <div style={{ fontWeight: 600, fontSize: 16, color: "#6b7280", marginBottom: 8 }}>No Results Yet</div>
            <div style={{ fontSize: 12, color: "#9ca3af", marginBottom: 16 }}>Execute tests from the Execute Validation tab to see results here</div>
            <button 
              onClick={() => setActivePage("execute")}
              style={{ 
                padding: "10px 24px", 
                borderRadius: 6, 
                border: "none",
                background: "#0078d4", 
                color: "#ffffff", 
                fontWeight: 700, 
                fontSize: 13, 
                cursor: "pointer"
              }}
            >
              Go to Execute Validation
            </button>
          </div>
        ) : (
          <>
            {/* Summary Cards */}
            <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 12, marginBottom: 24 }}>
              <div style={{ padding: "16px", background: "#f0fff4", border: "2px solid #10b981", borderRadius: 8 }}>
                <div style={{ fontSize: 11, color: "#059669", fontWeight: 600, marginBottom: 4 }}>✅ PASSED</div>
                <div style={{ fontSize: 32, fontWeight: 700, color: "#059669" }}>{passedTests}</div>
                <div style={{ fontSize: 10, color: "#6b7280", marginTop: 4 }}>{totalTests > 0 ? Math.round((passedTests / totalTests) * 100) : 0}% of total</div>
              </div>
              <div style={{ padding: "16px", background: "#fef2f2", border: "2px solid #dc2626", borderRadius: 8 }}>
                <div style={{ fontSize: 11, color: "#dc2626", fontWeight: 600, marginBottom: 4 }}>❌ FAILED</div>
                <div style={{ fontSize: 32, fontWeight: 700, color: "#dc2626" }}>{failedTests}</div>
                <div style={{ fontSize: 10, color: "#6b7280", marginTop: 4 }}>{totalTests > 0 ? Math.round((failedTests / totalTests) * 100) : 0}% of total</div>
              </div>
              <div style={{ padding: "16px", background: "#eff6ff", border: "2px solid #2563eb", borderRadius: 8 }}>
                <div style={{ fontSize: 11, color: "#2563eb", fontWeight: 600, marginBottom: 4 }}>📊 AVG SCORE</div>
                <div style={{ fontSize: 32, fontWeight: 700, color: "#2563eb" }}>{avgScore}</div>
                <div style={{ fontSize: 10, color: "#6b7280", marginTop: 4 }}>Out of 100</div>
              </div>
              <div style={{ padding: "16px", background: passRate >= 70 ? "#f0fff4" : "#fef2f2", border: `2px solid ${passRate >= 70 ? "#10b981" : "#dc2626"}`, borderRadius: 8 }}>
                <div style={{ fontSize: 11, color: passRate >= 70 ? "#059669" : "#dc2626", fontWeight: 600, marginBottom: 4 }}>🎯 PASS RATE</div>
                <div style={{ fontSize: 32, fontWeight: 700, color: passRate >= 70 ? "#059669" : "#dc2626" }}>{passRate}%</div>
                <div style={{ fontSize: 10, color: "#6b7280", marginTop: 4 }}>{passedTests}/{totalTests} tests</div>
              </div>
            </div>

            {/* Detailed Results Table */}
            <div style={{ fontWeight: 700, fontSize: 14, marginBottom: 12, color: "#1a1a2e" }}>
              📋 Detailed Test Results ({totalTests} tests)
            </div>
            <div style={{ overflowY: "auto", maxHeight: "calc(100vh - 500px)", border: "1px solid #e5e7eb", borderRadius: 8 }}>
              <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 12 }}>
                <thead style={{ background: "#f9fafb", position: "sticky", top: 0, zIndex: 10 }}>
                  <tr>
                    <th style={{ padding: "12px 16px", textAlign: "left", borderBottom: "2px solid #d1d5db", fontWeight: 700, fontSize: 11, color: "#111827" }}>Test ID</th>
                    <th style={{ padding: "12px 16px", textAlign: "left", borderBottom: "2px solid #d1d5db", fontWeight: 700, fontSize: 11, color: "#111827" }}>Test Case</th>
                    <th style={{ padding: "12px 16px", textAlign: "left", borderBottom: "2px solid #d1d5db", fontWeight: 700, fontSize: 11, color: "#111827" }}>Category</th>
                    <th style={{ padding: "12px 16px", textAlign: "center", borderBottom: "2px solid #d1d5db", fontWeight: 700, fontSize: 11, color: "#111827" }}>Status</th>
                    <th style={{ padding: "12px 16px", textAlign: "center", borderBottom: "2px solid #d1d5db", fontWeight: 700, fontSize: 11, color: "#111827" }}>Score</th>
                    <th style={{ padding: "12px 16px", textAlign: "center", borderBottom: "2px solid #d1d5db", fontWeight: 700, fontSize: 11, color: "#111827" }}>Duration</th>
                    <th style={{ padding: "12px 16px", textAlign: "left", borderBottom: "2px solid #d1d5db", fontWeight: 700, fontSize: 11, color: "#111827" }}>Issues</th>
                  </tr>
                </thead>
                <tbody>
                  {executionResults.map((result, i) => {
                    const isPassed = result.status === "passed" || result.pass;
                    return (
                      <tr key={i} style={{ background: i % 2 === 0 ? "#ffffff" : "#f9fafb" }}>
                        <td style={{ padding: "12px 16px", borderBottom: "1px solid #e5e7eb", color: "#3b82f6", fontWeight: 600, fontFamily: "monospace" }}>
                          {result.testId || result.id}
                        </td>
                        <td style={{ padding: "12px 16px", borderBottom: "1px solid #e5e7eb", color: "#111827", fontWeight: 500 }}>
                          {result.testCase || result.type}
                        </td>
                        <td style={{ padding: "12px 16px", borderBottom: "1px solid #e5e7eb" }}>
                          <span style={{ padding: "4px 8px", borderRadius: 4, background: "#eff6ff", border: "1px solid #bfdbfe", fontSize: 10.5, fontWeight: 600, color: "#1e40af" }}>
                            {result.category}
                          </span>
                        </td>
                        <td style={{ padding: "12px 16px", borderBottom: "1px solid #e5e7eb", textAlign: "center" }}>
                          <span style={{ 
                            padding: "5px 12px", 
                            borderRadius: 4, 
                            background: isPassed ? "#f0fff4" : "#fef2f2",
                            border: `2px solid ${isPassed ? "#10b981" : "#dc2626"}`,
                            fontSize: 11, 
                            fontWeight: 700,
                            color: isPassed ? "#059669" : "#dc2626"
                          }}>
                            {isPassed ? "✅ PASS" : "❌ FAIL"}
                          </span>
                        </td>
                        <td style={{ padding: "12px 16px", borderBottom: "1px solid #e5e7eb", textAlign: "center" }}>
                          <div style={{ fontWeight: 700, fontSize: 14, color: result.score >= 70 ? "#059669" : "#dc2626" }}>
                            {result.score || 0}
                          </div>
                          <div style={{ width: "60px", height: "4px", background: "#e5e7eb", borderRadius: 2, margin: "4px auto 0", overflow: "hidden" }}>
                            <div style={{ 
                              width: `${result.score || 0}%`, 
                              height: "100%", 
                              background: result.score >= 70 ? "#10b981" : "#dc2626"
                            }}/>
                          </div>
                        </td>
                        <td style={{ padding: "12px 16px", borderBottom: "1px solid #e5e7eb", textAlign: "center", color: "#6b7280", fontSize: 11 }}>
                          {result.execution_time ? `${result.execution_time.toFixed(2)}s` : `${result.duration}ms`}
                        </td>
                        <td style={{ padding: "12px 16px", borderBottom: "1px solid #e5e7eb", color: "#dc2626", fontSize: 11 }}>
                          {result.issues && result.issues.length > 0 ? result.issues.join(', ') : '-'}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>

            {/* Action Buttons */}
            <div style={{ marginTop: 20, display: "flex", gap: 12 }}>
              <button 
                onClick={() => { setActivePage("data-sources"); setExecutionResults([]); setGeneratedTests([]); setSelectedTestTypes([]); setSelectedTests({}); setPrompt(""); setExecutionStatus("idle"); }} 
                style={{ 
                  flex: 1,
                  padding: "12px", 
                  borderRadius: 6, 
                  border: "1px solid #d1d5db", 
                  background: "#ffffff", 
                  color: "#1a1a2e", 
                  fontWeight: 700, 
                  fontSize: 13, 
                  cursor: "pointer"
                }}
              >
                🔄 Start New Test Cycle
              </button>
              <button 
                onClick={downloadExecutionReport}
                style={{ 
                  flex: 1,
                  padding: "12px", 
                  borderRadius: 6, 
                  border: "none",
                  background: "#10b981", 
                  color: "#ffffff", 
                  fontWeight: 700, 
                  fontSize: 13, 
                  cursor: "pointer"
                }}
              >
                📥 Download Full Report (Excel)
              </button>
            </div>
          </>
        )}
      </div>
    );
  };

  const renderQuickGuidePage = () => {
    return (
      <div style={{ maxWidth: 1280, margin: "0 auto", background: "#ffffff", borderRadius: 16, padding: 0, boxShadow: "0 8px 32px rgba(0,0,0,0.08)", animation: "slideIn 0.4s ease-out" }}>
        {/* Header */}
        <div style={{ background: "linear-gradient(135deg, #e55a2b 0%, #ff7043 50%, #d14819 100%)", color: "#ffffff", padding: "36px 44px", borderRadius: "16px 16px 0 0", position: "relative", overflow: "hidden" }}>
          <div style={{ position: "absolute", top: -50, right: -50, width: 200, height: 200, borderRadius: "50%", background: "rgba(255,255,255,0.1)", filter: "blur(40px)" }}></div>
          <div style={{ position: "absolute", bottom: -30, left: -30, width: 150, height: 150, borderRadius: "50%", background: "rgba(255,255,255,0.08)", filter: "blur(30px)" }}></div>
          <div style={{ position: "relative", zIndex: 1 }}>
            <h2 style={{ margin: 0, fontSize: 28, fontWeight: 800, marginBottom: 10, letterSpacing: "-0.5px" }}>📘 Quick Guide - RAG TestGen Framework</h2>
            <p style={{ margin: 0, fontSize: 15, color: "#ffe4db", fontWeight: 500, lineHeight: 1.6 }}>Understand how the Enterprise RAG Testing & Validation Engine works</p>
          </div>
        </div>

        {/* Content */}
        <div style={{ padding: "44px 48px" }}>
          
          {/* Overview */}
          <section style={{ marginBottom: 48 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 14, marginBottom: 22 }}>
              <div style={{ width: 52, height: 52, borderRadius: "50%", background: "linear-gradient(135deg, #e55a2b 0%, #ff7043 100%)", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 26, boxShadow: "0 6px 20px rgba(229,90,43,0.25)" }}>🎯</div>
              <h3 style={{ margin: 0, fontSize: 20, fontWeight: 800, color: "#111827", letterSpacing: "-0.3px" }}>What is RAG TestGen?</h3>
            </div>
            <p style={{ margin: 0, fontSize: 15, color: "#4b5563", lineHeight: 1.9, paddingLeft: 66, fontWeight: 450 }}>
              RAG TestGen is an <strong style={{ color: "#111827", fontWeight: 700 }}>Enterprise-grade automated testing framework</strong> designed specifically for Retrieval-Augmented Generation (RAG) AI systems. 
              It helps you ensure your RAG pipeline delivers accurate, reliable, and high-quality results by automating the validation process across your entire AI workflow.
            </p>
          </section>

          {/* How It Works */}
          <section style={{ marginBottom: 48 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 14, marginBottom: 22 }}>
              <div style={{ width: 52, height: 52, borderRadius: "50%", background: "linear-gradient(135deg, #0078d4 0%, #0056a3 100%)", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 26, color: "#ffffff", boxShadow: "0 6px 20px rgba(0,120,212,0.25)" }}>⚙️</div>
              <h3 style={{ margin: 0, fontSize: 20, fontWeight: 800, color: "#111827", letterSpacing: "-0.3px" }}>How the Framework Works</h3>
            </div>
            <div style={{ paddingLeft: 66 }}>
              <div style={{ position: "relative", paddingLeft: 32, marginBottom: 26, paddingBottom: 26, borderLeft: "2px solid #e5e7eb" }}>
                <div style={{ position: "absolute", left: -16, top: 12, width: 32, height: 32, borderRadius: "50%", background: "linear-gradient(135deg, #e55a2b 0%, #ff7043 100%)", color: "#ffffff", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 15, fontWeight: 800, boxShadow: "0 4px 12px rgba(229,90,43,0.3)", border: "3px solid #ffffff" }}>1</div>
                <div style={{ paddingTop: 8, paddingLeft: 12 }}>
                  <div style={{ fontSize: 17, fontWeight: 700, color: "#111827", marginBottom: 8, letterSpacing: "-0.2px" }}>Connect Your Data Sources</div>
                  <div style={{ fontSize: 14.5, color: "#6b7280", lineHeight: 1.8, fontWeight: 450 }}>
                    Configure connections to SharePoint, Azure DevOps, Jira, or GitHub where your RAG system retrieves information from. The framework fetches actual data to generate realistic test scenarios.
                  </div>
                </div>
              </div>

              <div style={{ position: "relative", paddingLeft: 32, marginBottom: 26, paddingBottom: 26, borderLeft: "2px solid #e5e7eb" }}>
                <div style={{ position: "absolute", left: -16, top: 12, width: 32, height: 32, borderRadius: "50%", background: "linear-gradient(135deg, #0078d4 0%, #0056a3 100%)", color: "#ffffff", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 15, fontWeight: 800, boxShadow: "0 4px 12px rgba(0,120,212,0.3)", border: "3px solid #ffffff" }}>2</div>
                <div style={{ paddingTop: 8, paddingLeft: 12 }}>
                  <div style={{ fontSize: 17, fontWeight: 700, color: "#111827", marginBottom: 8, letterSpacing: "-0.2px" }}>Select Test Types</div>
                  <div style={{ fontSize: 14.5, color: "#6b7280", lineHeight: 1.8, fontWeight: 450 }}>
                    Choose from 23 comprehensive test categories covering retrieval accuracy, response quality, security, performance, and more. Each category includes validated checklists derived from RAG best practices.
                  </div>
                </div>
              </div>

              <div style={{ position: "relative", paddingLeft: 32, marginBottom: 26, paddingBottom: 26, borderLeft: "2px solid #e5e7eb" }}>
                <div style={{ position: "absolute", left: -16, top: 12, width: 32, height: 32, borderRadius: "50%", background: "linear-gradient(135deg, #10b981 0%, #059669 100%)", color: "#ffffff", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 15, fontWeight: 800, boxShadow: "0 4px 12px rgba(16,185,129,0.3)", border: "3px solid #ffffff" }}>3</div>
                <div style={{ paddingTop: 8, paddingLeft: 12 }}>
                  <div style={{ fontSize: 17, fontWeight: 700, color: "#111827", marginBottom: 8, letterSpacing: "-0.2px" }}>Generate Test Cases</div>
                  <div style={{ fontSize: 14.5, color: "#6b7280", lineHeight: 1.8, fontWeight: 450 }}>
                    Use <strong style={{ color: "#111827", fontWeight: 700 }}>Custom Mode</strong> for standard comprehensive tests (40-45 tests per source) or <strong style={{ color: "#111827", fontWeight: 700 }}>AI Mode</strong> for exhaustive testing with 3-5 test scenarios per checklist item, including positive, negative, edge cases, and integration tests.
                  </div>
                </div>
              </div>

              <div style={{ position: "relative", paddingLeft: 32, marginBottom: 0 }}>
                <div style={{ position: "absolute", left: -16, top: 12, width: 32, height: 32, borderRadius: "50%", background: "linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%)", color: "#ffffff", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 15, fontWeight: 800, boxShadow: "0 4px 12px rgba(37,99,235,0.3)", border: "3px solid #ffffff" }}>4</div>
                <div style={{ paddingTop: 8, paddingLeft: 12 }}>
                  <div style={{ fontSize: 17, fontWeight: 700, color: "#111827", marginBottom: 8, letterSpacing: "-0.2px" }}>Execute & Validate</div>
                  <div style={{ fontSize: 14.5, color: "#6b7280", lineHeight: 1.8, fontWeight: 450 }}>
                    Execute your generated test cases and validate results. Each test includes detailed steps, expected outcomes, sample data, and automation feasibility indicators.
                  </div>
                </div>
              </div>
            </div>
          </section>

          {/* Key Features */}
          <section style={{ marginBottom: 48 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 14, marginBottom: 22 }}>
              <div style={{ width: 52, height: 52, borderRadius: "50%", background: "linear-gradient(135deg, #10b981 0%, #059669 100%)", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 26, color: "#ffffff", boxShadow: "0 6px 20px rgba(16,185,129,0.25)" }}>✨</div>
              <h3 style={{ margin: 0, fontSize: 20, fontWeight: 800, color: "#111827", letterSpacing: "-0.3px" }}>Key Features</h3>
            </div>
            <div style={{ paddingLeft: 66, display: "grid", gridTemplateColumns: "1fr 1fr", gap: 22 }}>
              <div style={{ padding: 22, background: "linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%)", border: "2px solid #86efac", borderRadius: 12, boxShadow: "0 4px 12px rgba(134,239,172,0.15)", transition: "transform 0.2s, box-shadow 0.2s", cursor: "pointer" }}>
                <div style={{ fontSize: 16, fontWeight: 800, color: "#065f46", marginBottom: 8, letterSpacing: "-0.2px" }}>📊 Source-Specific Testing</div>
                <div style={{ fontSize: 13.5, color: "#047857", lineHeight: 1.7, fontWeight: 500 }}>Tests are generated based on actual data from your connected sources</div>
              </div>
              <div style={{ padding: 22, background: "linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%)", border: "2px solid #93c5fd", borderRadius: 12, boxShadow: "0 4px 12px rgba(147,197,253,0.15)", transition: "transform 0.2s, box-shadow 0.2s", cursor: "pointer" }}>
                <div style={{ fontSize: 16, fontWeight: 800, color: "#1e40af", marginBottom: 8, letterSpacing: "-0.2px" }}>🤖 AI-Enhanced Generation</div>
                <div style={{ fontSize: 13.5, color: "#1e3a8a", lineHeight: 1.7, fontWeight: 500 }}>Intelligent test case creation with context-aware scenarios</div>
              </div>
              <div style={{ padding: 22, background: "linear-gradient(135deg, #fef3c7 0%, #fde68a 100%)", border: "2px solid #fcd34d", borderRadius: 12, boxShadow: "0 4px 12px rgba(252,211,77,0.15)", transition: "transform 0.2s, box-shadow 0.2s", cursor: "pointer" }}>
                <div style={{ fontSize: 16, fontWeight: 800, color: "#92400e", marginBottom: 8, letterSpacing: "-0.2px" }}>✅ 483 Pre-Generated Tests</div>
                <div style={{ fontSize: 13.5, color: "#78350f", lineHeight: 1.7, fontWeight: 500 }}>Comprehensive validation catalog ready to execute</div>
              </div>
              <div style={{ padding: 22, background: "linear-gradient(135deg, #fce7f3 0%, #fbcfe8 100%)", border: "2px solid #f9a8d4", borderRadius: 12, boxShadow: "0 4px 12px rgba(249,168,212,0.15)", transition: "transform 0.2s, box-shadow 0.2s", cursor: "pointer" }}>
                <div style={{ fontSize: 16, fontWeight: 800, color: "#831843", marginBottom: 8, letterSpacing: "-0.2px" }}>🎯 Selective Testing</div>
                <div style={{ fontSize: 13.5, color: "#701a3f", lineHeight: 1.7, fontWeight: 500 }}>Generate tests only for selected folders and files</div>
              </div>
            </div>
          </section>

          {/* Best Practices */}
          <section>
            <div style={{ display: "flex", alignItems: "center", gap: 14, marginBottom: 22 }}>
              <div style={{ width: 52, height: 52, borderRadius: "50%", background: "linear-gradient(135deg, #f59e0b 0%, #d97706 100%)", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 26, color: "#ffffff", boxShadow: "0 6px 20px rgba(245,158,11,0.25)" }}>💡</div>
              <h3 style={{ margin: 0, fontSize: 20, fontWeight: 800, color: "#111827", letterSpacing: "-0.3px" }}>Best Practices</h3>
            </div>
            <div style={{ paddingLeft: 66 }}>
              <ul style={{ margin: 0, paddingLeft: 28, fontSize: 14.5, color: "#4b5563", lineHeight: 2.4, fontWeight: 500 }}>
                <li style={{ marginBottom: 8 }}>Start with <strong style={{ color: "#111827", fontWeight: 700 }}>Custom Mode</strong> to get familiar with test generation</li>
                <li style={{ marginBottom: 8 }}>Use <strong style={{ color: "#111827", fontWeight: 700 }}>AI Mode</strong> when you need exhaustive coverage with detailed scenarios</li>
                <li style={{ marginBottom: 8 }}>Select specific folders/files to focus testing on critical areas</li>
                <li style={{ marginBottom: 8 }}>Review generated tests in the table view for easy analysis</li>
                <li style={{ marginBottom: 8 }}>Execute pre-generated tests from the Execute Validation tab for quick validation</li>
                <li>Configure and save multiple connection profiles for different environments</li>
              </ul>
            </div>
          </section>
        </div>
      </div>
    );
  };

  const renderCurrentPage = () => {
    switch (activePage) {
      case "data-sources": return renderDataSourcesPage();
      case "test-type": return renderTestTypePage();
      case "generate": return renderGeneratePage();
      case "review": return renderReviewTestsPage();
      case "execute": return renderExecutePage();
      case "chatbot": return renderChatbotPage();
      case "results": return renderResultsPage();
      case "quick-guide": return renderQuickGuidePage();
      default: return renderDataSourcesPage();
    }
  };

  /* ═════════════════════════════════════════════════════════════════════════
     MAIN RENDER
  ═════════════════════════════════════════════════════════════════════════ */

  return (
    <div style={{ display: "flex", flexDirection: "column", height: "100vh", fontFamily: "'Inter', 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif", fontSize: 13, color: "#111827", background: "linear-gradient(135deg, #E0E7FF 0%, #EDE9FE 20%, #E0F2FE 40%, #DBEAFE 60%, #E0E7FF 100%)", backgroundSize: "400% 400%", animation: "gradientShift 20s ease infinite", overflow: "hidden" }}>
      
      {/* CSS for animations and transitions */}
      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
        
        /* Subtle animated gradient background */
        @keyframes gradientShift {
          0% { background-position: 0% 50%; }
          50% { background-position: 100% 50%; }
          100% { background-position: 0% 50%; }
        }
        
        /* Smooth transitions for all interactive elements */
        button, input, select, .card, .source-card, .nav-item {
          transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
        }
        
        /* Button click feedback */
        button:active {
          transform: scale(0.98);
        }
        
        /* Card hover effects */
        .hoverable-card:hover {
          transform: translateY(-2px);
          box-shadow: 0 6px 16px rgba(0,0,0,0.1) !important;
        }
        
        /* Animations */
        @keyframes spin {
          0% { transform: rotate(0deg); }
          100% { transform: rotate(360deg); }
        }
        @keyframes slideIn {
          from { transform: translateY(-10px); opacity: 0; }
          to { transform: translateY(0); opacity: 1; }
        }
        @keyframes pulse {
          0%, 100% { opacity: 1; }
          50% { opacity: 0.5; }
        }
        @keyframes fadeIn {
          from { opacity: 0; }
          to { opacity: 1; }
        }
        @keyframes bounce {
          0%, 100% { transform: translateY(0); }
          50% { transform: translateY(-6px); }
        }
      `}</style>
      
      {/* Top Bar */}
      <div style={{ height: 56, background: "linear-gradient(135deg, #ffffff 0%, #fafbfc 100%)", borderBottom: "1px solid #e5e7eb", display: "flex", alignItems: "center", justifyContent: "space-between", padding: "0 24px", flexShrink: 0, boxShadow: "0 2px 8px rgba(0,0,0,0.06), 0 1px 3px rgba(0,0,0,0.04)", zIndex: 100 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 7 }}>
            <div style={{ width: 13, height: 13, borderRadius: "50%", background: "linear-gradient(135deg, #ff6b6b 0%, #ff5f57 100%)", boxShadow: "0 2px 4px rgba(255,95,87,0.3)" }} />
            <div style={{ width: 13, height: 13, borderRadius: "50%", background: "linear-gradient(135deg, #ffd93d 0%, #febc2e 100%)", boxShadow: "0 2px 4px rgba(254,188,46,0.3)" }} />
            <div style={{ width: 13, height: 13, borderRadius: "50%", background: "linear-gradient(135deg, #6bcf7f 0%, #28c840 100%)", boxShadow: "0 2px 4px rgba(40,200,64,0.3)" }} />
          </div>
          <div style={{ lineHeight: 1 }}>
            <div style={{ display: "flex", alignItems: "baseline", gap: 10 }}>
              <span style={{ fontWeight: 800, fontSize: 24, background: "linear-gradient(135deg, #2563EB 0%, #1e40af 100%)", WebkitBackgroundClip: "text", WebkitTextFillColor: "transparent", letterSpacing: "-0.5px" }}>RAG TestGen</span>
            </div>
            <div style={{ fontSize: 12, color: "#6B7280", marginTop: 4, fontWeight: 500 }}>Enterprise RAG Testing & Validation Engine</div>
          </div>
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 7, background: "linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%)", border: "1.5px solid #bfdbfe", borderRadius: 24, padding: "7px 16px", color: "#2563eb", fontWeight: 700, fontSize: 12.5, boxShadow: "0 2px 8px rgba(37,99,235,0.15)", transition: "all 0.2s" }}>
            <CloudAI />AI Powered
          </div>
          <div style={{ width: 38, height: 38, borderRadius: "50%", background: "linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)", display: "flex", alignItems: "center", justifyContent: "center", color: "#ffffff", fontWeight: 800, fontSize: 13, boxShadow: "0 4px 12px rgba(37,99,235,0.3)", cursor: "pointer", transition: "transform 0.2s" }}>KS</div>
        </div>
      </div>

      {/* Body: Sidebar + Main */}
      <div style={{ display: "flex", flex: 1, overflow: "hidden" }}>
        
        {/* Sidebar */}
        <div style={{ width: navOpen ? 260 : 52, background: "linear-gradient(180deg, #F8FAFC 0%, #EEF2FF 100%)", borderRight: "1px solid #E5E7EB", display: "flex", flexDirection: "column", flexShrink: 0, transition: "width 0.3s cubic-bezier(0.4, 0, 0.2, 1)", overflow: "hidden", boxShadow: "2px 0 12px rgba(0,0,0,0.06), 1px 0 3px rgba(0,0,0,0.03)" }}>
          <div style={{ display: "flex", alignItems: "center", justifyContent: navOpen ? "space-between" : "center", padding: navOpen ? "16px 18px" : "16px 0", borderBottom: "1px solid #E5E7EB", minHeight: 52, gap: 10, background: "linear-gradient(135deg, #F8FAFC 0%, #EFF6FF 100%)" }}>
            {navOpen && (
              <div style={{ display: "flex", alignItems: "center", gap: 9 }}>
                <Hamburger />
                <span style={{ fontSize: 15, fontWeight: 800, color: "#64748B", letterSpacing: 1.2 }}>NAVIGATION</span>
              </div>
            )}
            <button onClick={() => setNavOpen(p => !p)} style={{ border: "none", background: "none", cursor: "pointer", padding: 2, display: "flex", alignItems: "center" }}>
              <ArrowLeft />
            </button>
          </div>

          {navOpen && (
            <>
              <div style={{ display: "flex", alignItems: "center", gap: 8, padding: "16px 18px 12px", marginTop: 16 }}>
                <IcPerson />
                <span style={{ fontSize: 15, fontWeight: 800, color: "#6b7280", letterSpacing: 1.1 }}>USER INFORMATION</span>
              </div>
              <div 
                onClick={() => setActivePage("quick-guide")} 
                style={{ position: "relative", display: "flex", alignItems: "center", gap: 12, padding: "11px 18px 11px 15px", cursor: "pointer", background: activePage === "quick-guide" ? "linear-gradient(135deg, #DBEAFE 0%, #BFDBFE 100%)" : "transparent", borderLeft: "3px solid transparent", borderRight: "3px solid transparent", transition: "all 0.2s cubic-bezier(0.4, 0, 0.2, 1)", borderRadius: activePage === "quick-guide" ? "0 10px 10px 0" : "0", boxShadow: activePage === "quick-guide" ? "0 2px 6px rgba(37,99,235,0.12)" : "none" }}
                onMouseEnter={(e) => { if (activePage !== "quick-guide") { e.currentTarget.style.background = "#EEF2FF"; e.currentTarget.style.color = "#1E3A8A"; } }}
                onMouseLeave={(e) => { if (activePage !== "quick-guide") { e.currentTarget.style.background = "transparent"; e.currentTarget.style.color = "inherit"; } }}
              >
                {/* Left accent bar for active state */}
                {activePage === "quick-guide" && (
                  <div style={{ position: "absolute", left: -3, top: 6, bottom: 6, width: 4, background: "linear-gradient(180deg, #2563EB 0%, #1D4ED8 100%)", borderRadius: "0 4px 4px 0" }} />
                )}
                <IcDoc />
                <span style={{ fontSize: 16, fontWeight: activePage === "quick-guide" ? 700 : 600, color: activePage === "quick-guide" ? "#1D4ED8" : "#64748B", letterSpacing: "0.2px" }}>Quick Guide</span>
              </div>
              
              {/* Divider between sections */}
              <div style={{ height: 1, background: "linear-gradient(90deg, transparent 0%, #cbd5e1 50%, transparent 100%)", margin: "20px 12px 16px" }}></div>
              
              <div style={{ display: "flex", alignItems: "center", gap: 8, padding: "16px 18px 12px", marginTop: 0 }}>
                <div style={{ width: 9, height: 9, borderRadius: "50%", background: "linear-gradient(135deg, #1677FF 0%, #0958D9 100%)", boxShadow: "0 2px 4px rgba(22,119,255,0.3)" }}/>
                <span style={{ fontSize: 15, fontWeight: 800, color: "#1677FF", letterSpacing: 1.1 }}>CONFIGURATION & EXECUTION</span>
              </div>

              {NAV_ITEMS.map(({ id, label, Icon }) => {
                const active = activePage === id;
                return (
                  <div 
                    key={id} 
                    onClick={() => setActivePage(id)} 
                    style={{ position: "relative", display: "flex", alignItems: "center", gap: 12, padding: "11px 18px 11px 15px", cursor: "pointer", background: active ? "linear-gradient(135deg, #EBF4FF 0%, #D6E4FF 100%)" : "transparent", borderLeft: "3px solid transparent", borderRight: "3px solid transparent", transition: "all 0.2s cubic-bezier(0.4, 0, 0.2, 1)", borderRadius: active ? "0 10px 10px 0" : "0", boxShadow: active ? "0 2px 6px rgba(22,119,255,0.12)" : "none" }}
                    onMouseEnter={(e) => { if (!active) { e.currentTarget.style.background = "#F5F9FF"; } }}
                    onMouseLeave={(e) => { if (!active) { e.currentTarget.style.background = "transparent"; } }}
                  >
                    {/* Left accent bar for active state */}
                    {active && (
                      <div style={{ position: "absolute", left: -3, top: 6, bottom: 6, width: 4, background: "linear-gradient(180deg, #1677FF 0%, #0958D9 100%)", borderRadius: "0 4px 4px 0" }} />
                    )}
                    <Icon active={active} />
                    <span style={{ fontSize: 16, fontWeight: active ? 700 : 600, color: active ? "#1677FF" : "#64748B", letterSpacing: "0.2px" }}>{label}</span>
                  </div>
                );
              })}
            </>
          )}
        </div>

        {/* Main Content */}
        <div style={{ flex: 1, display: "flex", flexDirection: "column", overflow: "hidden" }}>
          <div style={{ flex: 1, overflowY: "auto", background: "transparent", padding: "32px 40px" }}>
            {renderCurrentPage()}
          </div>
        </div>
      </div>

      {/* Configuration Modal */}
      {modal && (() => {
        const src = SOURCES.find(s => s.id === modal);
        const isJira = modal === "jira";
        const isSharePoint = modal === "sharepoint";
        const isGithub = modal === "github";
        const isAzureDevOps = modal === "azure";
        const isAzureSearch = modal === "azuresearch";
        const needsWideModal = isJira || isSharePoint || isGithub || isAzureDevOps || isAzureSearch;
        
        // Check if saved configurations exist
        const hasSavedConfigs = Object.keys(savedConfigs).length > 0;
        
        return (
          <div onClick={() => { setModal(null); setConnectionStatus(null); setConnectionStatusMessage(''); }} style={{ position: "fixed", inset: 0, background: "rgba(0,0,0,0.45)", display: "flex", alignItems: "center", justifyContent: "center", zIndex: 1000 }}>
            <div onClick={(e) => e.stopPropagation()} style={{ background: "#ffffff", borderRadius: 10, padding: 28, width: needsWideModal ? 580 : 420, boxShadow: "0 8px 32px rgba(0,0,0,0.22)", maxHeight: "90vh", overflow: "auto" }}>
              <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 6 }}>
                <div style={{ display: "flex", alignItems: "center", gap:10 }}>
                  <src.Icon />
                  <h3 style={{ margin: 0, fontSize: 16, fontWeight: 700 }}>Configure {src.name}</h3>
                </div>
                {hasSavedConfigs && (
                  <button 
                    onClick={() => {
                      if (confirm(`Clear all saved configurations for ${src.name}?`)) {
                        clearSavedConfig(modal);
                      }
                    }}
                    style={{ padding: "5px 10px", borderRadius: 5, border: "1px solid #dc2626", background: "#fee2e2", color: "#dc2626", cursor: "pointer", fontSize: 11, fontWeight: 600 }}>
                    🗑️ Clear All
                  </button>
                )}
              </div>
              
              <p style={{ margin: "4px 0 16px", color: "#718096", fontSize: 12 }}>
                {isJira ? "Configure Azure Cognitive Search connection for Jira index" : 
                 isSharePoint ? "Connect to your SharePoint document library" : 
                 isGithub ? "Connect to your GitHub repository" :
                 isAzureDevOps ? "Connect to your Azure DevOps organization" :
                 isAzureSearch ? "Connect to your Azure Cognitive Search index" :
                 "Enter your credentials to authenticate"}
              </p>
              
              {/* Saved Configurations Selector */}
              {hasSavedConfigs && (
                <div style={{ marginBottom: 18, padding: "14px", background: "#f0fdf4", border: "1px solid #86efac", borderRadius: 8 }}>
                  <label style={{ display: "flex", fontSize: 12, fontWeight: 700, color: "#065f46", marginBottom: 8, alignItems: "center", gap: 6 }}>
                    <span style={{ fontSize: 14 }}>💾</span>
                    Load Saved Configuration
                  </label>
                  <div style={{ display: "flex", gap: 8 }}>
                    <select 
                      value={selectedSavedConfig}
                      onChange={(e) => {
                        // Resolve the correct sourceId for storage
                        let resolvedSourceId = modal;
                        if (modal === 'jira') {
                          resolvedSourceId = jiraConnectionType === 'azure' ? 'jira_azure' : 'jira_direct';
                        }
                        handleSelectSavedConfig(resolvedSourceId, e.target.value);
                      }}
                      style={{ flex: 1, padding: "8px 12px", border: "1px solid #86efac", borderRadius: 6, fontSize: 12.5, fontFamily: "inherit", cursor: "pointer", background: "#ffffff" }}>
                      <option value="">-- Select a configuration --</option>
                      {Object.keys(savedConfigs).map(name => (
                        <option key={name} value={name}>{name}</option>
                      ))}
                    </select>
                    {selectedSavedConfig && (
                      <button 
                        onClick={() => {
                          if (confirm(`Delete configuration "${selectedSavedConfig}"?`)) {
                            // Resolve the correct sourceId for storage
                            let resolvedSourceId = modal;
                            if (modal === 'jira') {
                              resolvedSourceId = jiraConnectionType === 'azure' ? 'jira_azure' : 'jira_direct';
                            }
                            deleteSavedConfig(resolvedSourceId, selectedSavedConfig);
                          }
                        }}
                        style={{ padding: "8px 12px", borderRadius: 6, border: "1px solid #dc2626", background: "#ffffff", color: "#dc2626", cursor: "pointer", fontSize: 11, fontWeight: 600 }}>
                        🗑️ Delete
                      </button>
                    )}
                  </div>
                  {selectedSavedConfig && savedConfigs[selectedSavedConfig]?.savedAt && (
                    <div style={{ fontSize: 10.5, color: "#065f46", marginTop: 6, fontWeight: 500 }}>
                      Saved on: {new Date(savedConfigs[selectedSavedConfig].savedAt).toLocaleString()}
                    </div>
                  )}
                </div>
              )}

              {isSharePoint ? (
                // SharePoint Configuration - Multiple Auth Options
                <>
                  <div style={{ marginBottom: 14 }}>
                    <label style={{ display: "block", fontSize: 12, fontWeight: 600, color: "#1a1a2e", marginBottom: 8 }}>
                      Authentication Method
                    </label>
                    <div style={{ display: "flex", gap: 10 }}>
                      <button
                        onClick={() => setSharePointAuthMethod("credentials")}
                        style={{
                          flex: 1, padding: "10px", border: sharePointAuthMethod === "credentials" ? "2px solid #10b981" : "1px solid #d1d5db",
                          borderRadius: 6, background: sharePointAuthMethod === "credentials" ? "#d1fae5" : "#ffffff",
                          cursor: "pointer", fontWeight: sharePointAuthMethod === "credentials" ? 700 : 600, fontSize: 12,
                          color: sharePointAuthMethod === "credentials" ? "#065f46" : "#4b5563"
                        }}
                      >
                        👤 Username/Password
                        <div style={{ fontSize: 10, fontWeight: 500, marginTop: 2 }}>✅ No Setup Required</div>
                      </button>
                      <button
                        onClick={() => setSharePointAuthMethod("oauth")}
                        style={{
                          flex: 1, padding: "10px", border: sharePointAuthMethod === "oauth" ? "2px solid #0078d4" : "1px solid #d1d5db",
                          borderRadius: 6, background: sharePointAuthMethod === "oauth" ? "#e6f3ff" : "#ffffff",
                          cursor: "pointer", fontWeight: sharePointAuthMethod === "oauth" ? 700 : 600, fontSize: 12,
                          color: sharePointAuthMethod === "oauth" ? "#0078d4" : "#4b5563"
                        }}
                      >
                        🔐 Azure AD OAuth
                        <div style={{ fontSize: 10, fontWeight: 500, marginTop: 2 }}>⚙️ Needs Admin Setup</div>
                      </button>
                    </div>
                  </div>

                  <div style={{ marginBottom: 14 }}>
                    <label style={{ display: "block", fontSize: 12, fontWeight: 600, color: "#1a1a2e", marginBottom: 5 }}>
                      SharePoint Site URL
                    </label>
                    <input 
                      type="text" 
                      value={sharePointSiteUrl}
                      onChange={(e) => setSharePointSiteUrl(e.target.value)}
                      placeholder="https://yourcompany.sharepoint.com/sites/YourSite" 
                      style={{ width: "100%", padding: "8px 12px", border: "1px solid #d1d5db", borderRadius: 6, fontSize: 12.5, boxSizing: "border-box", fontFamily: "inherit" }}
                    />
                    <div style={{ fontSize: 10.5, color: "#6b7280", marginTop: 4 }}>Example: https://winwireinc.sharepoint.com/sites/TestingCoE9</div>
                  </div>

                  <div style={{ marginBottom: 14 }}>
                    <label style={{ display: "block", fontSize: 12, fontWeight: 600, color: "#1a1a2e", marginBottom: 5 }}>
                      Document Library Path
                    </label>
                    <input 
                      type="text" 
                      value={sharePointLibraryPath}
                      onChange={(e) => setSharePointLibraryPath(e.target.value)}
                      placeholder="Shared Documents/General" 
                      style={{ width: "100%", padding: "8px 12px", border: "1px solid #d1d5db", borderRadius: 6, fontSize: 12.5, boxSizing: "border-box", fontFamily: "inherit" }}
                    />
                    <div style={{ fontSize: 10.5, color: "#6b7280", marginTop: 4 }}>Path to the document library you want to access</div>
                  </div>

                  {sharePointAuthMethod === "credentials" ? (
                    <>
                      <div style={{ backgroundColor: "#d1fae5", border: "1px solid #10b981", padding: "12px", borderRadius: 6, marginBottom: 14 }}>
                        <div style={{ fontSize: 12, fontWeight: 700, color: "#065f46", marginBottom: 6 }}>✅ Simple Authentication</div>
                        <div style={{ fontSize: 11.5, color: "#065f46", lineHeight: 1.5 }}>
                          Just enter your SharePoint username and password. Uses Microsoft's public authentication (no app registration needed).
                          <br/><br/>
                          <strong>Note:</strong> If your organization requires MFA or has disabled password authentication, you'll need to use Azure AD OAuth instead.
                        </div>
                      </div>

                      <div style={{ marginBottom: 14 }}>
                        <label style={{ display: "block", fontSize: 12, fontWeight: 600, color: "#1a1a2e",  marginBottom: 5 }}>
                          Username (Email)
                        </label>
                        <input 
                          type="text" 
                          value={sharePointUsername}
                          onChange={(e) => setSharePointUsername(e.target.value)}
                          placeholder="your.email@winwire.com" 
                          style={{ width: "100%", padding: "8px 12px", border: "1px solid #d1d5db", borderRadius: 6, fontSize: 12.5, boxSizing: "border-box", fontFamily: "inherit" }}
                        />
                      </div>

                      <div style={{ marginBottom: 14 }}>
                        <label style={{ display: "block", fontSize: 12, fontWeight: 600, color: "#1a1a2e", marginBottom: 5 }}>
                          Password
                        </label>
                        <input 
                          type="password" 
                          value={sharePointPassword}
                          onChange={(e) => setSharePointPassword(e.target.value)}
                          placeholder="Enter your SharePoint password" 
                          style={{ width: "100%", padding: "8px 12px", border: "1px solid #d1d5db", borderRadius: 6, fontSize: 12.5, boxSizing: "border-box", fontFamily: "inherit" }}
                        />
                      </div>
                    </>
                  ) : (
                    <>
                      <div style={{ backgroundColor: "#dbeafe", border: "1px solid #60a5fa", padding: "12px", borderRadius: 6, marginBottom: 14 }}>
                        <div style={{ fontSize: 12, fontWeight: 700, color: "#1e40af", marginBottom: 6 }}>🔐 Azure AD Authentication Required</div>
                        <div style={{ fontSize: 11.5, color: "#1e40af", lineHeight: 1.5, marginBottom: 8 }}>
                          SharePoint Online requires Azure AD app credentials. <strong>Don't have them?</strong> Follow these steps:
                        </div>
                        <ol style={{ margin: 0, paddingLeft: 18, fontSize: 11, color: "#1e40af", lineHeight: 1.6 }}>
                          <li>Go to <a href="https://portal.azure.com" target="_blank" style={{ color: "#0078d4", textDecoration: "underline" }}>portal.azure.com</a></li>
                          <li>Azure AD → App registrations → New registration</li>
                          <li>Name: "SharePoint Connector", Register</li>
                          <li>Copy <strong>Tenant ID</strong> and <strong>Client ID</strong></li>
                          <li>Certificates & secrets → New secret → Copy <strong>Value</strong></li>
                          <li>API permissions → Add SharePoint → Sites.Read.All → Grant consent</li>
                          <li>Paste all three values below</li>
                        </ol>
                      </div>

                      <div style={{ marginBottom: 14 }}>
                        <label style={{ display: "block", fontSize: 12, fontWeight: 600, color: "#1a1a2e", marginBottom: 5 }}>
                          Tenant ID (Directory ID)
                        </label>
                        <input 
                          type="text" 
                          value={sharePointTenantId}
                          onChange={(e) => setSharePointTenantId(e.target.value)}
                          placeholder="xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx" 
                          style={{ width: "100%", padding: "8px 12px", border: "1px solid #d1d5db", borderRadius: 6, fontSize: 12.5, boxSizing: "border-box", fontFamily: "inherit" }}
                        />
                      </div>

                      <div style={{ marginBottom: 14 }}>
                        <label style={{ display: "block", fontSize: 12, fontWeight: 600, color: "#1a1a2e", marginBottom: 5 }}>
                          Client ID (Application ID)
                        </label>
                        <input 
                          type="text" 
                          value={sharePointClientId}
                          onChange={(e) => setSharePointClientId(e.target.value)}
                          placeholder="xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx" 
                          style={{ width: "100%", padding: "8px 12px", border: "1px solid #d1d5db", borderRadius: 6, fontSize: 12.5, boxSizing: "border-box", fontFamily: "inherit" }}
                        />
                      </div>

                      <div style={{ marginBottom: 14 }}>
                        <label style={{ display: "block", fontSize: 12, fontWeight: 600, color: "#1a1a2e", marginBottom: 5 }}>
                          Client Secret
                        </label>
                        <input 
                          type="password" 
                          value={sharePointClientSecret}
                          onChange={(e) => setSharePointClientSecret(e.target.value)}
                          placeholder="Enter client secret" 
                          style={{ width: "100%", padding: "8px 12px", border: "1px solid #d1d5db", borderRadius: 6, fontSize: 12.5, boxSizing: "border-box", fontFamily: "inherit" }}
                        />
                      </div>
                    </>
                  )}

                  {connectionStatus && (
                    <div style={{ 
                      marginBottom: 16, 
                      padding: "12px 14px", 
                      borderRadius: 6, 
                      background: connectionStatus.status === "success" ? "#d1fae5" : connectionStatus.status === "error" ? "#fee2e2" : "#fef3c7",
                      border: `1px solid ${connectionStatus.status === "success" ? "#6ee7b7" : connectionStatus.status === "error" ? "#fca5a5" : "#fcd34d"}`
                    }}>
                      <div style={{ marginBottom: 6 }}>
                        <span style={{ 
                          fontSize: 13, 
                          fontWeight: 700, 
                          color: connectionStatus.status === "success" ? "#065f46" : connectionStatus.status === "error" ? "#991b1b" : "#92400e"
                        }}>
                          {connectionStatus.message}
                        </span>
                      </div>
                      {connectionStatus.details && connectionStatus.status === "error" && (
                        <div style={{ fontSize: 11, color: "#991b1b", marginTop: 6, fontFamily: "monospace", background: "#fff", padding: 6, borderRadius: 4 }}>
                          {connectionStatus.details}
                        </div>
                      )}
                    </div>
                  )}

                  {/* Save Configuration Section */}
                  <div style={{ marginBottom: 16, padding: "12px", background: "#fef3c7", border: "1px solid #fcd34d", borderRadius: 6 }}>
                    <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#92400e", marginBottom: 8 }}>
                      💾 Save This Configuration
                    </label>
                    <div style={{ display: "flex", gap: 8 }}>
                      <input 
                        type="text"
                        value={configName}
                        onChange={(e) => setConfigName(e.target.value)}
                        placeholder="Enter configuration name (e.g., 'Production', 'Dev Environment')"
                        style={{ flex: 1, padding: "8px 12px", border: "1px solid #fcd34d", borderRadius: 6, fontSize: 12.5, boxSizing: "border-box" }}
                      />
                      <button 
                        onClick={() => handleSaveConfiguration('sharepoint')}
                        disabled={!configName.trim()}
                        style={{ 
                          padding: "8px 16px", 
                          borderRadius: 6, 
                          border: "none", 
                          background: configName.trim() ? "#eab308" : "#d1d5db", 
                          color: "#ffffff", 
                          fontWeight: 700, 
                          fontSize: 12,
                          cursor: configName.trim() ? "pointer" : "not-allowed",
                          opacity: configName.trim() ? 1 : 0.6
                        }}>
                        💾 Save
                      </button>
                    </div>
                    <div style={{ fontSize: 10, color: "#92400e", marginTop: 6 }}>
                      Save your credentials with a memorable name for easy reuse later
                    </div>
                  </div>

                  <div style={{ display: "flex", gap: 10, marginTop: 6 }}>
                    <button 
                      onClick={() => { setModal(null); setConnectionStatus(null); }}
                      style={{ flex: 1, padding: "9px", border: "1px solid #d1d5db", borderRadius: 6, background: "#ffffff", cursor: "pointer", fontWeight: 600, fontSize: 13, color: "#4b5563" }}>
                      Cancel
                    </button>
                    <button 
                      onClick={testSharePointConnection}
                      disabled={isTestingConnection || !sharePointSiteUrl || 
                        (sharePointAuthMethod === "oauth" && (!sharePointTenantId || !sharePointClientId || !sharePointClientSecret)) ||
                        (sharePointAuthMethod === "credentials" && (!sharePointUsername || !sharePointPassword))}
                      style={{ 
                        flex: 1, padding: "9px", border: "1px solid #0078d4", borderRadius: 6, background: "#ffffff", 
                        cursor: (isTestingConnection || !sharePointSiteUrl || 
                          (sharePointAuthMethod === "oauth" && (!sharePointTenantId || !sharePointClientId || !sharePointClientSecret)) ||
                          (sharePointAuthMethod === "credentials" && (!sharePointUsername || !sharePointPassword))) ? "not-allowed" : "pointer", 
                        fontWeight: 600, fontSize: 13, color: "#0078d4", 
                        opacity: (isTestingConnection || !sharePointSiteUrl || 
                          (sharePointAuthMethod === "oauth" && (!sharePointTenantId || !sharePointClientId || !sharePointClientSecret)) ||
                          (sharePointAuthMethod === "credentials" && (!sharePointUsername || !sharePointPassword))) ? 0.5 : 1 
                      }}>
                      {isTestingConnection ? "Testing..." : "Test Connection"}
                    </button>
                    <button 
                      onClick={saveSharePointConnection}
                      disabled={isTestingConnection || !connectionStatus || connectionStatus.status !== "success"}
                      style={{ flex: 1, padding: "9px", border: "none", borderRadius: 6, background: connectionStatus?.status === "success" ? "#10b981" : "#9ca3af", color: "#ffffff", cursor: (isTestingConnection || !connectionStatus || connectionStatus.status !== "success") ? "not-allowed" : "pointer", fontWeight: 700, fontSize: 13 }}>
                      Save & Connect
                    </button>
                  </div>
                </>
              ) : isJira ? (
                // Jira Configuration with Connection Type Toggle
                <>
                  {/* Connection Type Toggle */}
                  <div style={{ marginBottom: 20 }}>
                    <label style={{ display: "block", fontSize: 12, fontWeight: 600, color: "#1a1a2e", marginBottom: 8 }}>
                      Connection Type
                    </label>
                    <div style={{ display: "flex", gap: 10 }}>
                      <button
                        onClick={() => setJiraConnectionType("direct")}
                        style={{
                          flex: 1, padding: "12px", border: jiraConnectionType === "direct" ? "2px solid #0052cc" : "1px solid #d1d5db",
                          borderRadius: 6, background: jiraConnectionType === "direct" ? "#e6f3ff" : "#ffffff",
                          cursor: "pointer", fontWeight: jiraConnectionType === "direct" ? 700 : 600, fontSize: 12,
                          color: jiraConnectionType === "direct" ? "#0052cc" : "#4b5563"
                        }}
                      >
                        🔗 Direct Jira API
                        <div style={{ fontSize: 10, fontWeight: 500, marginTop: 2 }}>✅ Live Data</div>
                      </button>
                      <button
                        onClick={() => setJiraConnectionType("azure")}
                        style={{
                          flex: 1, padding: "12px", border: jiraConnectionType === "azure" ? "2px solid #0078d4" : "1px solid #d1d5db",
                          borderRadius: 6, background: jiraConnectionType === "azure" ? "#e6f3ff" : "#ffffff",
                          cursor: "pointer", fontWeight: jiraConnectionType === "azure" ? 700 : 600, fontSize: 12,
                          color: jiraConnectionType === "azure" ? "#0078d4" : "#4b5563"
                        }}
                      >
                        🔍 Azure Search
                        <div style={{ fontSize: 10, fontWeight: 500, marginTop: 2 }}>📊 Indexed Data</div>
                      </button>
                    </div>
                  </div>

                  {jiraConnectionType === "direct" ? (
                    // Direct Jira API Configuration
                    <div key={`jira-direct-${selectedSavedConfig}`}>
                      <div style={{ marginBottom: 14 }}>
                        <label style={{ display: "block", fontSize: 12, fontWeight: 600, color: "#1a1a2e", marginBottom: 5 }}>
                          Jira URL
                        </label>
                        <input 
                          type="text" 
                          value={jiraUrl}
                          onChange={(e) => setJiraUrl(e.target.value)}
                          placeholder="https://your-domain.atlassian.net" 
                          style={{ width: "100%", padding: "8px 12px", border: "1px solid #d1d5db", borderRadius: 6, fontSize: 12.5, boxSizing: "border-box", fontFamily: "inherit" }}
                        />
                      </div>

                      <div style={{ marginBottom: 14 }}>
                        <label style={{ display: "block", fontSize: 12, fontWeight: 600, color: "#1a1a2e", marginBottom: 5 }}>
                          Email
                        </label>
                        <input 
                          type="email" 
                          value={jiraEmail}
                          onChange={(e) => setJiraEmail(e.target.value)}
                          placeholder="your.email@company.com" 
                          style={{ width: "100%", padding: "8px 12px", border: "1px solid #d1d5db", borderRadius: 6, fontSize: 12.5, boxSizing: "border-box", fontFamily: "inherit" }}
                        />
                      </div>

                      <div style={{ marginBottom: 14 }}>
                        <label style={{ display: "block", fontSize: 12, fontWeight: 600, color: "#1a1a2e", marginBottom: 5 }}>
                          API Token
                        </label>
                        <input 
                          type="password" 
                          value={jiraApiToken}
                          onChange={(e) => setJiraApiToken(e.target.value)}
                          placeholder="Enter Jira API token" 
                          style={{ width: "100%", padding: "8px 12px", border: "1px solid #d1d5db", borderRadius: 6, fontSize: 12.5, boxSizing: "border-box", fontFamily: "inherit" }}
                        />
                        <div style={{ fontSize: 10, color: "#6b7280", marginTop: 4 }}>
                          Generate at: Account Settings → Security → API tokens
                        </div>
                      </div>
                    </div>
                  ) : (
                    // Azure Search Configuration
                    <div key={`jira-azure-${selectedSavedConfig}`}>
                      <div style={{ marginBottom: 14 }}>
                        <label style={{ display: "block", fontSize: 12, fontWeight: 600, color: "#1a1a2e", marginBottom: 5 }}>
                          Azure Search URL
                        </label>
                        <input 
                          type="text" 
                          value={azureSearchUrl}
                          onChange={(e) => setAzureSearchUrl(e.target.value)}
                          placeholder="https://your-service.search.windows.net" 
                          style={{ width: "100%", padding: "8px 12px", border: "1px solid #d1d5db", borderRadius: 6, fontSize: 12.5, boxSizing: "border-box", fontFamily: "inherit" }}
                        />
                      </div>

                      <div style={{ marginBottom: 14 }}>
                        <label style={{ display: "block", fontSize: 12, fontWeight: 600, color: "#1a1a2e", marginBottom: 5 }}>
                          API Key
                        </label>
                        <input 
                          type="password" 
                          value={azureApiKey}
                          onChange={(e) => setAzureApiKey(e.target.value)}
                          placeholder="Enter Azure Search API key" 
                          style={{ width: "100%", padding: "8px 12px", border: "1px solid #d1d5db", borderRadius: 6, fontSize: 12.5, boxSizing: "border-box", fontFamily: "inherit" }}
                        />
                      </div>

                      <div style={{ marginBottom: 14 }}>
                        <label style={{ display: "block", fontSize: 12, fontWeight: 600, color: "#1a1a2e", marginBottom: 5 }}>
                          Index Name
                        </label>
                        <input 
                          type="text" 
                          value={azureIndexName}
                          onChange={(e) => setAzureIndexName(e.target.value)}
                          placeholder="jira_index_v5_custom_fields" 
                          style={{ width: "100%", padding: "8px 12px", border: "1px solid #d1d5db", borderRadius: 6, fontSize: 12.5, boxSizing: "border-box", fontFamily: "inherit" }}
                        />
                      </div>
                    </div>
                  )}

                  {/* Connection Status */}
                  {connectionStatus && (
                    <div style={{ 
                      marginBottom: 16, 
                      padding: "12px 14px", 
                      borderRadius: 6, 
                      background: connectionStatus.status === "success" ? "#d1fae5" : connectionStatus.status === "error" ? "#fee2e2" : "#fef3c7",
                      border: `1px solid ${connectionStatus.status === "success" ? "#6ee7b7" : connectionStatus.status === "error" ? "#fca5a5" : "#fcd34d"}`
                    }}>
                      <div style={{ marginBottom: 6 }}>
                        <span style={{ 
                          fontSize: 13, 
                          fontWeight: 700, 
                          color: connectionStatus.status === "success" ? "#065f46" : connectionStatus.status === "error" ? "#991b1b" : "#92400e"
                        }}>
                          {connectionStatus.message}
                        </span>
                      </div>
                      {connectionStatus.fields_count && (
                        <div style={{ fontSize: 11.5, color: "#065f46", marginTop: 4 }}>
                          ✓ Index contains {connectionStatus.fields_count} fields
                          {connectionStatus.stats?.document_count && ` • ${connectionStatus.stats.document_count} documents`}
                        </div>
                      )}
                      {connectionStatus.details && connectionStatus.status === "error" && (
                        <div style={{ fontSize: 11, color: "#991b1b", marginTop: 6, fontFamily: "monospace", background: "#fff", padding: 6, borderRadius: 4 }}>
                          {connectionStatus.details}
                        </div>
                      )}
                    </div>
                  )}

                  {/* Save Configuration Section */}
                  <div style={{ marginBottom: 16, padding: "12px", background: "#fef3c7", border: "1px solid #fcd34d", borderRadius: 6 }}>
                    <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#92400e", marginBottom: 8 }}>
                      💾 Save This Configuration
                    </label>
                    <div style={{ display: "flex", gap: 8 }}>
                      <input 
                        type="text"
                        value={configName}
                        onChange={(e) => setConfigName(e.target.value)}
                        placeholder="Enter configuration name (e.g., 'Production', 'Dev Environment')"
                        style={{ flex: 1, padding: "8px 12px", border: "1px solid #fcd34d", borderRadius: 6, fontSize: 12.5, boxSizing: "border-box" }}
                      />
                      <button 
                        onClick={() => handleSaveConfiguration(jiraConnectionType === "azure" ? 'jira_azure' : 'jira_direct')}
                        disabled={!configName.trim()}
                        style={{ 
                          padding: "8px 16px", 
                          borderRadius: 6, 
                          border: "none", 
                          background: configName.trim() ? "#eab308" : "#d1d5db", 
                          color: "#ffffff", 
                          fontWeight: 700, 
                          fontSize: 12,
                          cursor: configName.trim() ? "pointer" : "not-allowed",
                          opacity: configName.trim() ? 1 : 0.6
                        }}>
                        💾 Save
                      </button>
                    </div>
                    <div style={{ fontSize: 10, color: "#92400e", marginTop: 6 }}>
                      Save your credentials with a memorable name for easy reuse later
                    </div>
                  </div>

                  {/* Action Buttons */}
                  <div style={{ display: "flex", gap: 10, marginTop: 6 }}>
                    <button 
                      onClick={() => { setModal(null); setConnectionStatus(null); }}
                      style={{ flex: 1, padding: "9px", border: "1px solid #d1d5db", borderRadius: 6, background: "#ffffff", cursor: "pointer", fontWeight: 600, fontSize: 13, color: "#4b5563" }}>
                      Cancel
                    </button>
                    {jiraConnectionType === "azure" ? (
                      <>
                        <button 
                          onClick={testAzureConnection}
                          disabled={isTestingConnection}
                          style={{ flex: 1, padding: "9px", border: "1px solid #0078d4", borderRadius: 6, background: "#ffffff", cursor: isTestingConnection ? "not-allowed" : "pointer", fontWeight: 600, fontSize: 13, color: "#0078d4" }}>
                          {isTestingConnection ? "Testing..." : "Test Connection"}
                        </button>
                        <button 
                          onClick={configureAzureConnection}
                          disabled={isTestingConnection || !connectionStatus || connectionStatus.status !== "success"}
                          style={{ flex: 1, padding: "9px", border: "none", borderRadius: 6, background: connectionStatus?.status === "success" ? "#10b981" : "#9ca3af", color: "#ffffff", cursor: (isTestingConnection || !connectionStatus || connectionStatus.status !== "success") ? "not-allowed" : "pointer", fontWeight: 700, fontSize: 13 }}>
                          Save & Connect
                        </button>
                      </>
                    ) : (
                      <button 
                        onClick={configureJiraDirectAPI}
                        disabled={isTestingConnection || !jiraUrl || !jiraEmail || !jiraApiToken}
                        style={{ flex: 1, padding: "9px", border: "none", borderRadius: 6, background: (!jiraUrl || !jiraEmail || !jiraApiToken) ? "#9ca3af" : "#0052cc", color: "#ffffff", cursor: (isTestingConnection || !jiraUrl || !jiraEmail || !jiraApiToken) ? "not-allowed" : "pointer", fontWeight: 700, fontSize: 13 }}>
                        {isTestingConnection ? "Connecting..." : "Test & Connect"}
                      </button>
                    )}
                  </div>
                </> 
              ) : isGithub ? (
                // GitHub Configuration
                <>
                  <div style={{ marginBottom: 14, padding: "10px", background: "#fef3c7", border: "1px solid #fbbf24", borderRadius: 6 }}>
                    <div style={{ display: "flex", gap: 8, alignItems: "start" }}>
                      <div style={{ fontSize: 16, marginTop: 2 }}>🔐</div>
                      <div style={{ flex: 1 }}>
                        <div style={{ fontSize: 12, fontWeight: 700, color: "#92400e", marginBottom: 4 }}>
                          Personal Access Token Required
                        </div>
                        <div style={{ fontSize: 11, color: "#92400e", lineHeight: 1.5 }}>
                          GitHub requires a Personal Access Token (PAT) instead of your password. It's more secure and gives you fine-grained permission control.
                        </div>
                        <a 
                          href="https://github.com/settings/tokens" 
                          target="_blank" 
                          rel="noopener noreferrer"
                          style={{ fontSize: 11, color: "#1e40af", textDecoration: "underline", display: "inline-block", marginTop: 6, fontWeight: 600 }}
                        >
                          Generate Token at GitHub Settings →
                        </a>
                      </div>
                    </div>
                  </div>

                  <div style={{ marginBottom: 14 }}>
                    <label style={{ display: "block", fontSize: 12, fontWeight: 600, color: "#1a1a2e", marginBottom: 5 }}>
                      GitHub Username
                    </label>
                    <input 
                      type="text"
                      value={githubUsername}
                      onChange={(e) => setGithubUsername(e.target.value)}
                      placeholder="Enter your GitHub username (e.g., octocat)"
                      style={{ width: "100%", padding: "8px 12px", border: "1px solid #d1d5db", borderRadius: 6, fontSize: 12.5, boxSizing: "border-box", fontFamily: "inherit" }}
                    />
                  </div>

                  <div style={{ marginBottom: 14 }}>
                    <label style={{ display: "block", fontSize: 12, fontWeight: 600, color: "#1a1a2e", marginBottom: 5 }}>
                      Personal Access Token (PAT)
                    </label>
                    <input 
                      type="password"
                      value={githubToken}
                      onChange={(e) => setGithubToken(e.target.value)}
                      placeholder="ghp_xxxxxxxxxxxxxxxxxxxx"
                      style={{ width: "100%", padding: "8px 12px", border: "1px solid #d1d5db", borderRadius: 6, fontSize: 12.5, boxSizing: "border-box", fontFamily: "inherit" }}
                    />
                    <div style={{ fontSize: 10, color: "#6b7280", marginTop: 4 }}>
                      Required scopes: <strong>repo</strong>, <strong>read:org</strong>
                    </div>
                  </div>

                  <div style={{ marginBottom: 14 }}>
                    <label style={{ display: "block", fontSize: 12, fontWeight: 600, color: "#1a1a2e", marginBottom: 5 }}>
                      Repository
                    </label>
                    <input 
                      type="text"
                      value={githubRepo}
                      onChange={(e) => setGithubRepo(e.target.value)}
                      placeholder="owner/repo-name (e.g., microsoft/vscode)"
                      style={{ width: "100%", padding: "8px 12px", border: "1px solid #d1d5db", borderRadius: 6, fontSize: 12.5, boxSizing: "border-box", fontFamily: "inherit" }}
                    />
                  </div>

                  <div style={{ marginBottom: 14 }}>
                    <label style={{ display: "block", fontSize: 12, fontWeight: 600, color: "#1a1a2e", marginBottom: 5 }}>
                      Branch (Optional)
                    </label>
                    <input 
                      type="text"
                      value={githubBranch}
                      onChange={(e) => setGithubBranch(e.target.value)}
                      placeholder="main (or master, develop, etc.)"
                      style={{ width: "100%", padding: "8px 12px", border: "1px solid #d1d5db", borderRadius: 6, fontSize: 12.5, boxSizing: "border-box", fontFamily: "inherit" }}
                    />
                  </div>

                  <div style={{ marginBottom: 14 }}>
                    <label style={{ display: "block", fontSize: 12, fontWeight: 600, color: "#1a1a2e", marginBottom: 5 }}>
                      Path in Repository (Optional)
                    </label>
                    <input 
                      type="text"
                      value={githubPath}
                      onChange={(e) => setGithubPath(e.target.value)}
                      placeholder="src/components (leave empty for root)"
                      style={{ width: "100%", padding: "8px 12px", border: "1px solid #d1d5db", borderRadius: 6, fontSize: 12.5, boxSizing: "border-box", fontFamily: "inherit" }}
                    />
                  </div>

                  {connectionStatusMessage && (
                    <div style={{ marginBottom: 14, padding: "10px 12px", background: connectionStatusMessage.includes("✅") ? "#d1fae5" : "#fee2e2", border: `1px solid ${connectionStatusMessage.includes("✅") ? "#10b981" : "#ef4444"}`, borderRadius: 6, fontSize: 12, color: connectionStatusMessage.includes("✅") ? "#065f46" : "#991b1b" }}>
                      {connectionStatusMessage}
                    </div>
                  )}

                  {/* Save Configuration Section */}
                  <div style={{ marginBottom: 16, padding: "12px", background: "#fef3c7", border: "1px solid #fcd34d", borderRadius: 6 }}>
                    <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#92400e", marginBottom: 8 }}>
                      💾 Save This Configuration
                    </label>
                    <div style={{ display: "flex", gap: 8 }}>
                      <input 
                        type="text"
                        value={configName}
                        onChange={(e) => setConfigName(e.target.value)}
                        placeholder="Enter configuration name (e.g., 'Production', 'Dev Environment')"
                        style={{ flex: 1, padding: "8px 12px", border: "1px solid #fcd34d", borderRadius: 6, fontSize: 12.5, boxSizing: "border-box" }}
                      />
                      <button 
                        onClick={() => handleSaveConfiguration('github')}
                        disabled={!configName.trim()}
                        style={{ 
                          padding: "8px 16px", 
                          borderRadius: 6, 
                          border: "none", 
                          background: configName.trim() ? "#eab308" : "#d1d5db", 
                          color: "#ffffff", 
                          fontWeight: 700, 
                          fontSize: 12,
                          cursor: configName.trim() ? "pointer" : "not-allowed",
                          opacity: configName.trim() ? 1 : 0.6
                        }}>
                        💾 Save
                      </button>
                    </div>
                    <div style={{ fontSize: 10, color: "#92400e", marginTop: 6 }}>
                      Save your credentials with a memorable name for easy reuse later
                    </div>
                  </div>

                  <div style={{ display: "flex", gap: 10, marginTop: 6 }}>
                    <button onClick={() => setModal(null)} style={{ flex: 1, padding: "9px", border: "1px solid #d1d5db", borderRadius: 6, background: "#ffffff", cursor: "pointer", fontWeight: 600, fontSize: 13, color: "#4b5563" }}>Cancel</button>
                    <button 
                      onClick={configureGithub}
                      disabled={isTestingConnection || !githubUsername || !githubToken || !githubRepo}
                      style={{ flex: 1, padding: "9px", border: "none", borderRadius: 6, background: (!githubUsername || !githubToken || !githubRepo) ? "#9ca3af" : "#24292f", color: "#ffffff", cursor: (isTestingConnection || !githubUsername || !githubToken || !githubRepo) ? "not-allowed" : "pointer", fontWeight: 700, fontSize: 13 }}>
                      {isTestingConnection ? "Connecting..." : "Test & Connect"}
                    </button>
                  </div>
                </>
              ) : isAzureSearch ? (
                // Azure Search Index Configuration
                <>
                  <div style={{ marginBottom: 14, padding: "10px", background: "#e6f3ff", border: "1px solid #0078d4", borderRadius: 6 }}>
                    <div style={{ display: "flex", gap: 8, alignItems: "start" }}>
                      <div style={{ fontSize: 16, marginTop: 2 }}>🔍</div>
                      <div style={{ flex: 1 }}>
                        <div style={{ fontSize: 12, fontWeight: 700, color: "#1e40af", marginBottom: 4 }}>
                          Azure Cognitive Search Configuration
                        </div>
                        <div style={{ fontSize: 11, color: "#1e40af", lineHeight: 1.5 }}>
                          Connect to your Azure Cognitive Search service to access indexed documents and data for test generation.
                        </div>
                      </div>
                    </div>
                  </div>

                  <div style={{ marginBottom: 14 }}>
                    <label style={{ display: "block", fontSize: 12, fontWeight: 600, color: "#1a1a2e", marginBottom: 5 }}>
                      Search Service URL
                    </label>
                    <input 
                      type="text"
                      value={azureSearchUrl}
                      onChange={(e) => setAzureSearchUrl(e.target.value)}
                      placeholder="https://your-service.search.windows.net"
                      style={{ width: "100%", padding: "8px 12px", border: "1px solid #d1d5db", borderRadius: 6, fontSize: 12.5, boxSizing: "border-box", fontFamily: "inherit" }}
                    />
                    <div style={{ fontSize: 10, color: "#6b7280", marginTop: 4 }}>
                      Your Azure Cognitive Search service endpoint URL
                    </div>
                  </div>

                  <div style={{ marginBottom: 14 }}>
                    <label style={{ display: "block", fontSize: 12, fontWeight: 600, color: "#1a1a2e", marginBottom: 5 }}>
                      API Key
                    </label>
                    <input 
                      type="password"
                      value={azureApiKey}
                      onChange={(e) => setAzureApiKey(e.target.value)}
                      placeholder="Enter your Admin or Query API key"
                      style={{ width: "100%", padding: "8px 12px", border: "1px solid #d1d5db", borderRadius: 6, fontSize: 12.5, boxSizing: "border-box", fontFamily: "inherit" }}
                    />
                    <div style={{ fontSize: 10, color: "#6b7280", marginTop: 4 }}>
                      Get this from Azure Portal → Keys section
                    </div>
                  </div>

                  <div style={{ marginBottom: 14 }}>
                    <label style={{ display: "block", fontSize: 12, fontWeight: 600, color: "#1a1a2e", marginBottom: 5 }}>
                      Index Name
                    </label>
                    <input 
                      type="text"
                      value={azureIndexName}
                      onChange={(e) => setAzureIndexName(e.target.value)}
                      placeholder="your-index-name"
                      style={{ width: "100%", padding: "8px 12px", border: "1px solid #d1d5db", borderRadius: 6, fontSize: 12.5, boxSizing: "border-box", fontFamily: "inherit" }}
                    />
                    <div style={{ fontSize: 10, color: "#6b7280", marginTop: 4 }}>
                      The name of the search index to query
                    </div>
                  </div>

                  <div style={{ marginBottom: 14 }}>
                    <label style={{ display: "block", fontSize: 12, fontWeight: 600, color: "#1a1a2e", marginBottom: 5 }}>
                      OpenAI API Key (Optional)
                    </label>
                    <input 
                      type="password"
                      value={azureOpenAIKey}
                      onChange={(e) => setAzureOpenAIKey(e.target.value)}
                      placeholder="sk-... (for AI-powered semantic search)"
                      style={{ width: "100%", padding: "8px 12px", border: "1px solid #d1d5db", borderRadius: 6, fontSize: 12.5, boxSizing: "border-box", fontFamily: "inherit" }}
                    />
                    <div style={{ fontSize: 10, color: "#6b7280", marginTop: 4 }}>
                      Optional: For semantic search and AI-enhanced querying
                    </div>
                  </div>

                  {connectionStatusMessage && (
                    <div style={{ marginBottom: 14, padding: "10px 12px", background: connectionStatusMessage.includes("✅") ? "#d1fae5" : "#fee2e2", border: `1px solid ${connectionStatusMessage.includes("✅") ? "#10b981" : "#ef4444"}`, borderRadius: 6, fontSize: 12, color: connectionStatusMessage.includes("✅") ? "#065f46" : "#991b1b" }}>
                      {connectionStatusMessage}
                    </div>
                  )}

                  {/* Save Configuration Section */}
                  <div style={{ marginBottom: 16, padding: "12px", background: "#e6f3ff", border: "1px solid #93c5fd", borderRadius: 6 }}>
                    <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#1e40af", marginBottom: 8 }}>
                      💾 Save This Configuration
                    </label>
                    <div style={{ display: "flex", gap: 8 }}>
                      <input 
                        type="text"
                        value={configName}
                        onChange={(e) => setConfigName(e.target.value)}
                        placeholder="Enter configuration name (e.g., 'Production Index', 'Dev Search')"
                        style={{ flex: 1, padding: "8px 12px", border: "1px solid #93c5fd", borderRadius: 6, fontSize: 12.5, boxSizing: "border-box" }}
                      />
                      <button 
                        onClick={() => handleSaveConfiguration('azuresearch')}
                        disabled={!configName.trim()}
                        style={{ 
                          padding: "8px 16px", 
                          borderRadius: 6, 
                          border: "none", 
                          background: configName.trim() ? "#0078d4" : "#d1d5db", 
                          color: "#ffffff", 
                          fontWeight: 700, 
                          fontSize: 12,
                          cursor: configName.trim() ? "pointer" : "not-allowed",
                          opacity: configName.trim() ? 1 : 0.6
                        }}>
                        💾 Save
                      </button>
                    </div>
                    <div style={{ fontSize: 10, color: "#1e40af", marginTop: 6 }}>
                      Save your search configuration for easy access later
                    </div>
                  </div>

                  <div style={{ display: "flex", gap: 10, marginTop: 6 }}>
                    <button onClick={() => setModal(null)} style={{ flex: 1, padding: "9px", border: "1px solid #d1d5db", borderRadius: 6, background: "#ffffff", cursor: "pointer", fontWeight: 600, fontSize: 13, color: "#4b5563" }}>Cancel</button>
                    <button 
                      onClick={async () => {
                        if (!azureSearchUrl || !azureApiKey || !azureIndexName) {
                          setConnectionStatusMessage("❌ Please fill in all required fields");
                          return;
                        }
                        setIsTestingConnection(true);
                        setConnectionStatusMessage("🔄 Testing connection...");
                        try {
                          const response = await fetch('http://localhost:5000/api/azure-search/test-connection', {
                            method: 'POST',
                            headers: { 'Content-Type': 'application/json' },
                            body: JSON.stringify({
                              search_url: azureSearchUrl,
                              api_key: azureApiKey,
                              index_name: azureIndexName,
                              connection_name: 'azuresearch',
                              openai_key: azureOpenAIKey || undefined
                            })
                          });
                          const data = await response.json();
                          if (data.status === 'success') {
                            setConnectionStatusMessage(data.message);
                            
                            // Mark source as configured
                            setConfiguredSources(p => ({ ...p, azuresearch: true }));
                            
                            // Mark source status as connected
                            setSourceStatuses(prev => ({ 
                              ...prev, 
                              azuresearch: { 
                                status: 'connected', 
                                message: 'Connected',
                                timestamp: new Date()
                              } 
                            }));
                            
                            // Fetch documents from Azure Search
                            try {
                              const searchResponse = await fetch('http://localhost:5000/api/azure-search/search', {
                                method: 'POST',
                                headers: { 'Content-Type': 'application/json' },
                                body: JSON.stringify({
                                  query: '*',
                                  connection_name: 'azuresearch',
                                  top: 50
                                })
                              });
                              const searchData = await searchResponse.json();
                              
                              console.log('[Azure Search] Raw search response:', searchData);
                              console.log('[Azure Search] Number of results:', searchData.results?.length || 0);
                              
                              if (searchData.status === 'success' && searchData.results && Array.isArray(searchData.results)) {
                                // Group snippets by parent document
                                const parentDocs = new Map();
                                
                                searchData.results.forEach((doc) => {
                                  const parentId = doc.snippet_parent_id || doc.id || doc.uid;
                                  const blobUrl = doc.blob_url || '';
                                  const snippet = doc.snippet || doc.content || doc.text || '';
                                  
                                  if (!parentDocs.has(parentId)) {
                                    // Extract filename from blob_url
                                    let fileName = 'Unknown Document';
                                    if (blobUrl) {
                                      const urlParts = blobUrl.split('/');
                                      fileName = urlParts[urlParts.length - 1] || fileName;
                                      // Decode URL encoding
                                      fileName = decodeURIComponent(fileName);
                                    }
                                    
                                    parentDocs.set(parentId, {
                                      id: parentId,
                                      name: fileName,
                                      type: 'document',
                                      source: 'azuresearch',
                                      content: snippet,
                                      snippets: [snippet],
                                      blob_url: blobUrl,
                                      metadata: doc
                                    });
                                  } else {
                                    // Add snippet to existing parent document
                                    const existing = parentDocs.get(parentId);
                                    existing.snippets.push(snippet);
                                    existing.content = existing.snippets.join('\n\n');
                                  }
                                });
                                
                                const fetchedFiles = Array.from(parentDocs.values());
                                
                                console.log('[Azure Search] Total snippets:', searchData.results.length);
                                console.log('[Azure Search] Unique parent documents:', fetchedFiles.length);
                                console.log('[Azure Search] Document names:', fetchedFiles.map(f => f.name));
                                
                                setSourceFiles(prev => ({ ...prev, azuresearch: fetchedFiles }));
                                logger.log(`✅ Fetched ${fetchedFiles.length} parent documents (${searchData.results.length} snippets) from Azure Search`);
                                setConnectionStatusMessage(`✅ Connected! Found ${fetchedFiles.length} documents`);
                              } else {
                                logger.warn('No documents found in Azure Search index');
                                setSourceFiles(prev => ({ ...prev, azuresearch: [] }));
                                setConnectionStatusMessage(`✅ Connected! No documents found in index`);
                              }
                            } catch (fetchError) {
                              logger.error('Failed to fetch documents:', fetchError);
                              setSourceFiles(prev => ({ ...prev, azuresearch: [] }));
                              setConnectionStatusMessage(`✅ Connected! (Could not fetch documents: ${fetchError.message})`);
                            }
                            
                            setActiveSource('azuresearch');
                            setTimeout(() => setModal(null), 2000);
                          } else {
                            setConnectionStatusMessage(`❌ ${data.message || 'Connection failed'}`);
                          }
                        } catch (error) {
                          setConnectionStatusMessage(`❌ Connection error: ${error.message}`);
                        } finally {
                          setIsTestingConnection(false);
                        }
                      }}
                      disabled={isTestingConnection || !azureSearchUrl || !azureApiKey || !azureIndexName}
                      style={{ flex: 1, padding: "9px", border: "none", borderRadius: 6, background: (!azureSearchUrl || !azureApiKey || !azureIndexName) ? "#9ca3af" : "#0078d4", color: "#ffffff", cursor: (isTestingConnection || !azureSearchUrl || !azureApiKey || !azureIndexName) ? "not-allowed" : "pointer", fontWeight: 700, fontSize: 13 }}>
                      {isTestingConnection ? "Connecting..." : "Test & Connect"}
                    </button>
                  </div>
                </>
              ) : modal === "azure" ? (
                // Azure DevOps Configuration
                <>
                  <div style={{ marginBottom: 14, padding: "10px", background: "#e6f3ff", border: "1px solid #0078d4", borderRadius: 6 }}>
                    <div style={{ display: "flex", gap: 8, alignItems: "start" }}>
                      <div style={{ fontSize: 16, marginTop: 2 }}>🔧</div>
                      <div style={{ flex: 1 }}>
                        <div style={{ fontSize: 12, fontWeight: 700, color: "#1e40af", marginBottom: 4 }}>
                          Personal Access Token (PAT) Required
                        </div>
                        <div style={{ fontSize: 11, color: "#1e40af", lineHeight: 1.5 }}>
                          Azure DevOps uses PATs for secure API access. Generate one in your Azure DevOps User Settings.
                        </div>
                      </div>
                    </div>
                  </div>

                  <div style={{ marginBottom: 14 }}>
                    <label style={{ display: "block", fontSize: 12, fontWeight: 600, color: "#1a1a2e", marginBottom: 5 }}>
                      Organization Name
                    </label>
                    <input 
                      type="text"
                      value={azureDevOpsOrg}
                      onChange={(e) => setAzureDevOpsOrg(e.target.value)}
                      placeholder="yourcompany (from dev.azure.com/yourcompany)"
                      style={{ width: "100%", padding: "8px 12px", border: "1px solid #d1d5db", borderRadius: 6, fontSize: 12.5, boxSizing: "border-box", fontFamily: "inherit" }}
                    />
                  </div>

                  <div style={{ marginBottom: 14 }}>
                    <label style={{ display: "block", fontSize: 12, fontWeight: 600, color: "#1a1a2e", marginBottom: 5 }}>
                      Personal Access Token (PAT)
                    </label>
                    <input 
                      type="password"
                      value={azureDevOpsToken}
                      onChange={(e) => setAzureDevOpsToken(e.target.value)}
                      placeholder="Enter your Azure DevOps PAT"
                      style={{ width: "100%", padding: "8px 12px", border: "1px solid #d1d5db", borderRadius: 6, fontSize: 12.5, boxSizing: "border-box", fontFamily: "inherit" }}
                    />
                    <div style={{ fontSize: 10, color: "#6b7280", marginTop: 4 }}>
                      Required scopes: <strong>Work Items (Read)</strong>, <strong>Code (Read)</strong>
                    </div>
                  </div>

                  <div style={{ marginBottom: 14 }}>
                    <label style={{ display: "block", fontSize: 12, fontWeight: 600, color: "#1a1a2e", marginBottom: 5 }}>
                      Project Name (Optional)
                    </label>
                    <input 
                      type="text"
                      value={azureDevOpsProject}
                      onChange={(e) => setAzureDevOpsProject(e.target.value)}
                      placeholder="Leave empty to access all projects"
                      style={{ width: "100%", padding: "8px 12px", border: "1px solid #d1d5db", borderRadius: 6, fontSize: 12.5, boxSizing: "border-box", fontFamily: "inherit" }}
                    />
                  </div>

                  {connectionStatus && (
                    <div style={{ 
                      marginBottom: 16, 
                      padding: "12px 14px", 
                      borderRadius: 6, 
                      background: connectionStatus.status === "success" ? "#d1fae5" : connectionStatus.status === "error" ? "#fee2e2" : "#fef3c7",
                      border: `1px solid ${connectionStatus.status === "success" ? "#6ee7b7" : connectionStatus.status === "error" ? "#fca5a5" : "#fcd34d"}`
                    }}>
                      <div>
                        <span style={{ 
                          fontSize: 13, 
                          fontWeight: 700, 
                          color: connectionStatus.status === "success" ? "#065f46" : connectionStatus.status === "error" ? "#991b1b" : "#92400e"
                        }}>
                          {connectionStatus.message}
                        </span>
                      </div>
                      {connectionStatus.details && connectionStatus.status === "error" && (
                        <div style={{ fontSize: 11, color: "#991b1b", marginTop: 6, fontFamily: "monospace", background: "#fff", padding: 6, borderRadius: 4 }}>
                          {connectionStatus.details}
                        </div>
                      )}
                    </div>
                  )}

                  {/* Save Configuration Section */}
                  <div style={{ marginBottom: 16, padding: "12px", background: "#fef3c7", border: "1px solid #fcd34d", borderRadius: 6 }}>
                    <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#92400e", marginBottom: 8 }}>
                      💾 Save This Configuration
                    </label>
                    <div style={{ display: "flex", gap: 8 }}>
                      <input 
                        type="text"
                        value={configName}
                        onChange={(e) => setConfigName(e.target.value)}
                        placeholder="Enter configuration name (e.g., 'Production', 'Dev Environment')"
                        style={{ flex: 1, padding: "8px 12px", border: "1px solid #fcd34d", borderRadius: 6, fontSize: 12.5, boxSizing: "border-box" }}
                      />
                      <button 
                        onClick={() => handleSaveConfiguration('azure')}
                        disabled={!configName.trim()}
                        style={{ 
                          padding: "8px 16px", 
                          borderRadius: 6, 
                          border: "none", 
                          background: configName.trim() ? "#eab308" : "#d1d5db", 
                          color: "#ffffff", 
                          fontWeight: 700, 
                          fontSize: 12,
                          cursor: configName.trim() ? "pointer" : "not-allowed",
                          opacity: configName.trim() ? 1 : 0.6
                        }}>
                        💾 Save
                      </button>
                    </div>
                    <div style={{ fontSize: 10, color: "#92400e", marginTop: 6 }}>
                      Save your credentials with a memorable name for easy reuse later
                    </div>
                  </div>

                  <div style={{ display: "flex", gap: 10, marginTop: 6 }}>
                    <button onClick={() => { setModal(null); setConnectionStatus(null); }} style={{ flex: 1, padding: "9px", border: "1px solid #d1d5db", borderRadius: 6, background: "#ffffff", cursor: "pointer", fontWeight: 600, fontSize: 13, color: "#4b5563" }}>Cancel</button>
                    <button 
                      onClick={configureAzureDevOps}
                      disabled={isTestingConnection || !azureDevOpsOrg || !azureDevOpsToken}
                      style={{ flex: 1, padding: "9px", border: "none", borderRadius: 6, background: (!azureDevOpsOrg || !azureDevOpsToken) ? "#9ca3af" : "#0078d4", color: "#ffffff", cursor: (isTestingConnection || !azureDevOpsOrg || !azureDevOpsToken) ? "not-allowed" : "pointer", fontWeight: 700, fontSize: 13 }}>
                      {isTestingConnection ? "Connecting..." : "Test & Connect"}
                    </button>
                  </div>
                </>
              ) : (
                // Generic configuration for other sources (fallback - should not be used)
                <>
                  <div style={{ marginBottom: 14, padding: "10px", background: "#f3f4f6", border: "1px solid #d1d5db", borderRadius: 6 }}>
                    <div style={{ fontSize: 12, fontWeight: 600, color: "#374151", marginBottom: 4 }}>
                      ⚠️ Configuration Not Yet Available
                    </div>
                    <div style={{ fontSize: 11, color: "#6b7280", lineHeight: 1.5 }}>
                      This data source configuration is coming soon. Please check back later.
                    </div>
                  </div>

                  <div style={{ display: "flex", gap: 10, marginTop: 6 }}>
                    <button onClick={() => setModal(null)} style={{ flex: 1, padding: "9px", border: "1px solid #d1d5db", borderRadius: 6, background: "#ffffff", cursor: "pointer", fontWeight: 600, fontSize: 13, color: "#4b5563" }}>Close</button>
                  </div>
                </>
              )}
            </div>
          </div>
        );
      })()}

      {/* Validation Checklist Modal */}
      {checklistModal && (() => {
        const testType = TEST_TYPES.find(t => t.id === checklistModal);
        const checklist = TEST_CHECKLISTS[checklistModal];
        if (!testType || !checklist) return null;
        
        return (
          <div onClick={() => setChecklistModal(null)} style={{ position: "fixed", inset: 0, background: "rgba(0,0,0,0.5)", display: "flex", alignItems: "center", justifyContent: "center", zIndex: 1000, padding: 20 }}>
            <div onClick={(e) => e.stopPropagation()} style={{ background: "#ffffff", borderRadius: 12, padding: 0, width: 920, maxHeight: "85vh", overflow: "hidden", boxShadow: "0 12px 48px rgba(0,0,0,0.25)", display: "flex", flexDirection: "column" }}>
              
              {/* Header */}
              <div style={{ background: "linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)", color: "#ffffff", padding: "22px 28px", borderRadius: "12px 12px 0 0" }}>
                <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
                  <div>
                    <h3 style={{ margin: 0, fontSize: 18, fontWeight: 700, marginBottom: 4 }}>{testType.name}</h3>
                    <p style={{ margin: 0, fontSize: 12.5, color: "#e0f2fe", fontWeight: 400 }}>{testType.desc}</p>
                  </div>
                  <button onClick={() => setChecklistModal(null)} style={{ width: 32, height: 32, borderRadius: "50%", border: "none", background: "rgba(255,255,255,0.15)", color: "#ffffff", cursor: "pointer", fontSize: 20, fontWeight: 700, display: "flex", alignItems: "center", justifyContent: "center", transition: "background 0.2s" }}>×</button>
                </div>
                <div style={{ display: "flex", alignItems: "center", gap: 8, marginTop: 12, background: "rgba(255,255,255,0.12)", padding: "8px 14px", borderRadius: 6 }}>
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <path d="M9 11l3 3L22 4"/>
                    <path d="M21 12v7a2 2 0 01-2 2H5a2 2 0 01-2-2V5a2 2 0 012-2h11"/>
                  </svg>
                  <span style={{ fontSize: 13, fontWeight: 600 }}>{testType.checks} Validation Checks</span>
                </div>
              </div>

              {/* Checklist Table */}
              <div style={{ flex: 1, overflowY: "auto", padding: "0" }}>
                <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 12.5 }}>
                  <thead style={{ position: "sticky", top: 0, background: "#f9fafb", zIndex: 10 }}>
                    <tr>
                      <th style={{ padding: "14px 20px", textAlign: "left", borderBottom: "2px solid #e5e7eb", color: "#374151", fontWeight: 700, fontSize: 11.5, textTransform: "uppercase", letterSpacing: 0.5, width: "28%" }}>Test Item</th>
                      <th style={{ padding: "14px 20px", textAlign: "left", borderBottom: "2px solid #e5e7eb", color: "#374151", fontWeight: 700, fontSize: 11.5, textTransform: "uppercase", letterSpacing: 0.5, width: "38%" }}>Validation Steps</th>
                      <th style={{ padding: "14px 20px", textAlign: "left", borderBottom: "2px solid #e5e7eb", color: "#374151", fontWeight: 700, fontSize: 11.5, textTransform: "uppercase", letterSpacing: 0.5, width: "34%" }}>Expected Result</th>
                    </tr>
                  </thead>
                  <tbody>
                    {checklist.map((check, idx) => (
                      <tr key={idx} style={{ background: idx % 2 === 0 ? "#ffffff" : "#f9fafb", transition: "background 0.15s" }}>
                        <td style={{ padding: "16px 20px", borderBottom: "1px solid #e5e7eb", color: "#111827", fontWeight: 600, verticalAlign: "top" }}>
                          <div style={{ display: "flex", alignItems: "flex-start", gap: 10 }}>
                            <div style={{ width: 22, height: 22, borderRadius: "50%", background: "#dbeafe", color: "#1d4ed8", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 11, fontWeight: 700, flexShrink: 0, marginTop: 1 }}>{idx + 1}</div>
                            <span>{check.item}</span>
                          </div>
                        </td>
                        <td style={{ padding: "16px 20px", borderBottom: "1px solid #e5e7eb", color: "#4b5563", lineHeight: 1.6, verticalAlign: "top" }}>{check.validation}</td>
                        <td style={{ padding: "16px 20px", borderBottom: "1px solid #e5e7eb", color: "#059669", fontWeight: 500, lineHeight: 1.6, verticalAlign: "top" }}>
                          <div style={{ display: "flex", alignItems: "flex-start", gap: 8 }}>
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#059669" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" style={{ flexShrink: 0, marginTop: 2 }}>
                              <polyline points="20 6 9 17 4 12"/>
                            </svg>
                            <span>{check.expected}</span>
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              {/* Footer */}
              <div style={{ background: "#f9fafb", padding: "16px 28px", borderTop: "1px solid #e5e7eb", display: "flex", alignItems: "center", justifyContent: "space-between" }}>
                <div style={{ fontSize: 12, color: "#6b7280" }}>
                  Total validation items: <span style={{ fontWeight: 700, color: "#111827" }}>{checklist.length}</span>
                </div>
                <button onClick={() => setChecklistModal(null)} style={{ padding: "9px 24px", borderRadius: 6, border: "none", cursor: "pointer", background: "#3b82f6", color: "#ffffff", fontWeight: 700, fontSize: 13, transition: "background 0.2s" }}>
                  Close
                </button>
              </div>
            </div>
          </div>
        );
      })()}

      {/* Test Case Detail Modal */}
      {testDetailModal && (() => {
        const testCase = TEST_CASES.find(t => t.id === testDetailModal);
        if (!testCase) return null;
        const priorityStyle = PRIORITY_COLORS[testCase.priority];
        
        return (
          <div onClick={() => setTestDetailModal(null)} style={{ position: "fixed", inset: 0, background: "rgba(0,0,0,0.5)", display: "flex", alignItems: "center", justifyContent: "center", zIndex: 1000, padding: 20 }}>
            <div onClick={(e) => e.stopPropagation()} style={{ background: "#ffffff", borderRadius: 12, padding: 0, width: 800, maxHeight: "85vh", overflow: "hidden", boxShadow: "0 12px 48px rgba(0,0,0,0.25)", display: "flex", flexDirection: "column" }}>
              
              {/* Header */}
              <div style={{ background: "linear-gradient(135deg, #0078d4 0%, #0052a3 100%)", color: "#ffffff", padding: "24px 28px", borderRadius: "12px 12px 0 0" }}>
                <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
                  <div style={{ flex: 1 }}>
                    <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 8 }}>
                      <span style={{ padding: "4px 10px", borderRadius: 5, background: "rgba(255,255,255,0.2)", fontSize: 11.5, fontWeight: 700, fontFamily: "monospace" }}>{testCase.id}</span>
                      <span style={{ padding: "4px 10px", borderRadius: 5, background: priorityStyle.bg, color: priorityStyle.color, fontSize: 11, fontWeight: 700, border: `1px solid ${priorityStyle.border}` }}>● {testCase.priority.toUpperCase()}</span>
                    </div>
                    <h3 style={{ margin: 0, fontSize: 19, fontWeight: 700, lineHeight: 1.3 }}>{testCase.title}</h3>
                  </div>
                  <button onClick={() => setTestDetailModal(null)} style={{ width: 34, height: 34, borderRadius: "50%", border: "none", background: "rgba(255,255,255,0.15)", color: "#ffffff", cursor: "pointer", fontSize: 22, fontWeight: 700, display: "flex", alignItems: "center", justifyContent: "center", transition: "background 0.2s", flexShrink: 0, marginLeft: 16 }}>×</button>
                </div>
              </div>

              {/* Content */}
              <div style={{ flex: 1, overflowY: "auto", padding: "28px" }}>
                
                {/* Category */}
                <div style={{ marginBottom: 24 }}>
                  <div style={{ fontSize: 11, fontWeight: 700, color: "#6b7280", letterSpacing: 0.5, textTransform: "uppercase", marginBottom: 8, display: "flex", alignItems: "center", gap: 6 }}>
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#6b7280" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                      <rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/>
                    </svg>
                    Category
                  </div>
                  <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
                    {testCase.categories.map(cat => (
                      <span key={cat} style={{ padding: "6px 12px", borderRadius: 6, background: "#eff6ff", border: "1px solid #bfdbfe", fontSize: 12.5, fontWeight: 600, color: "#1e40af" }}>{cat}</span>
                    ))}
                  </div>
                </div>

                {/* Description */}
                <div style={{ marginBottom: 24 }}>
                  <div style={{ fontSize: 11, fontWeight: 700, color: "#6b7280", letterSpacing: 0.5, textTransform: "uppercase", marginBottom: 8, display: "flex", alignItems: "center", gap: 6 }}>
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#6b7280" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                      <path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z"/><polyline points="14 2 14 8 20 8"/>
                    </svg>
                    Description
                  </div>
                  <div style={{ padding: "14px 16px", background: "#f9fafb", border: "1px solid #e5e7eb", borderRadius: 8, fontSize: 13, color: "#374151", lineHeight: 1.6 }}>
                    {testCase.description}
                  </div>
                </div>

                {/* Preconditions */}
                <div style={{ marginBottom: 24 }}>
                  <div style={{ fontSize: 11, fontWeight: 700, color: "#6b7280", letterSpacing: 0.5, textTransform: "uppercase", marginBottom: 8, display: "flex", alignItems: "center", gap: 6 }}>
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#6b7280" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                      <circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>
                    </svg>
                    Preconditions
                  </div>
                  <div style={{ padding: "14px 16px", background: "#fef3c7", border: "1px solid #fcd34d", borderRadius: 8, fontSize: 13, color: "#78350f", lineHeight: 1.6 }}>
                    {testCase.preconditions}
                  </div>
                </div>

                {/* Steps */}
                <div style={{ marginBottom: 24 }}>
                  <div style={{ fontSize: 11, fontWeight: 700, color: "#6b7280", letterSpacing: 0.5, textTransform: "uppercase", marginBottom: 8, display: "flex", alignItems: "center", gap: 6 }}>
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#6b7280" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                      <line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/><line x1="3" y1="6" x2="3.01" y2="6"/><line x1="3" y1="12" x2="3.01" y2="12"/><line x1="3" y1="18" x2="3.01" y2="18"/>
                    </svg>
                    Test Steps
                  </div>
                  <div style={{ padding: "14px 16px", background: "#dbeafe", border: "1px solid #93c5fd", borderRadius: 8, fontSize: 13, color: "#1e3a8a", lineHeight: 1.8, whiteSpace: "pre-wrap" }}>
                    {testCase.steps}
                  </div>
                </div>

                {/* Expected Result */}
                <div style={{ marginBottom: 0 }}>
                  <div style={{ fontSize: 11, fontWeight: 700, color: "#6b7280", letterSpacing: 0.5, textTransform: "uppercase", marginBottom: 8, display: "flex", alignItems: "center", gap: 6 }}>
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#6b7280" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                      <polyline points="20 6 9 17 4 12"/>
                    </svg>
                    Expected Result
                  </div>
                  <div style={{ padding: "14px 16px", background: "#d1fae5", border: "1px solid #6ee7b7", borderRadius: 8, fontSize: 13, color: "#065f46", lineHeight: 1.6, fontWeight: 500 }}>
                    {testCase.expectedResult}
                  </div>
                </div>

                {/* RAG Traceability (for RAG-generated tests) */}
                {testCase.source_file && (
                  <div style={{ marginTop: 24, paddingTop: 20, borderTop: "2px solid #e5e7eb" }}>
                    <div style={{ fontSize: 11.5, fontWeight: 700, color: "#1d4ed8", letterSpacing: 0.5, textTransform: "uppercase", marginBottom: 12, display: "flex", alignItems: "center", gap: 6 }}>
                      <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#1d4ed8" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                        <path d="M13 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V9z"/><polyline points="13 2 13 9 20 9"/>
                      </svg>
                      🎯 Source Traceability
                    </div>
                    
                    <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12, marginBottom: 14 }}>
                      <div style={{ padding: "10px 12px", background: "#eff6ff", border: "1px solid #bfdbfe", borderRadius: 6 }}>
                        <div style={{ fontSize: 10, fontWeight: 700, color: "#1d4ed8", marginBottom: 4 }}>SOURCE FILE</div>
                        <div style={{ fontSize: 12, fontWeight: 600, color: "#1e40af", wordBreak: "break-word" }}>{testCase.source_file}</div>
                        {testCase.source_file_path && (
                          <div style={{ fontSize: 10, color: "#3b82f6", marginTop: 2 }}>{testCase.source_file_path}</div>
                        )}
                      </div>
                      
                      <div style={{ padding: "10px 12px", background: "#fef3c7", border: "1px solid #fcd34d", borderRadius: 6 }}>
                        <div style={{ fontSize: 10, fontWeight: 700, color: "#92400e", marginBottom: 4 }}>FILE TYPE</div>
                        <div style={{ fontSize: 12, fontWeight: 600, color: "#78350f", textTransform: "capitalize" }}>{testCase.file_type || "N/A"}</div>
                      </div>
                    </div>
                    
                    {testCase.content_context && (
                      <div style={{ marginBottom: 14 }}>
                        <div style={{ fontSize: 10, fontWeight: 700, color: "#1d4ed8", marginBottom: 6 }}>CONTENT CONTEXT</div>
                        <div style={{ padding: "10px 12px", background: "#eff6ff", border: "1px solid #bfdbfe", borderRadius: 6, fontSize: 11.5, color: "#1e40af", lineHeight: 1.5, maxHeight: 80, overflowY: "auto" }}>
                          {testCase.content_context}
                        </div>
                      </div>
                    )}
                    
                    {testCase.validation_focus && testCase.validation_focus.length > 0 && (
                      <div style={{ marginBottom: 14 }}>
                        <div style={{ fontSize: 10, fontWeight: 700, color: "#1d4ed8", marginBottom: 6 }}>VALIDATION FOCUS</div>
                        <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                          {testCase.validation_focus.map((focus, idx) => (
                            <span key={idx} style={{ padding: "4px 9px", borderRadius: 4, background: "#dbeafe", border: "1px solid #93c5fd", fontSize: 10.5, fontWeight: 600, color: "#1e40af" }}>{focus}</span>
                          ))}
                        </div>
                      </div>
                    )}
                    
                    {testCase.dependencies && testCase.dependencies.length > 0 && (
                      <div style={{ marginBottom: 14 }}>
                        <div style={{ fontSize: 10, fontWeight: 700, color: "#1d4ed8", marginBottom: 6 }}>DEPENDENCIES</div>
                        <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                          {testCase.dependencies.map((dep, idx) => (
                            <span key={idx} style={{ padding: "4px 9px", borderRadius: 4, background: "#fef3c7", border: "1px solid #fde047", fontSize: 10.5, fontWeight: 600, color: "#854d0e" }}>{dep}</span>
                          ))}
                        </div>
                      </div>
                    )}
                    
                    {testCase.test_data_source && (
                      <div>
                        <div style={{ fontSize: 10, fontWeight: 700, color: "#1d4ed8", marginBottom: 6 }}>TEST DATA SOURCE</div>
                        <div style={{ padding: "8px 10px", background: "#d1fae5", border: "1px solid #6ee7b7", borderRadius: 6, fontSize: 11.5, color: "#065f46", fontWeight: 500 }}>
                          {testCase.test_data_source}
                        </div>
                      </div>
                    )}
                  </div>
                )}

                {/* Tags */}
                {testCase.tags && testCase.tags.length > 0 && (
                  <div style={{ marginTop: 24, paddingTop: 20, borderTop: "1px solid #e5e7eb" }}>
                    <div style={{ fontSize: 11, fontWeight: 700, color: "#6b7280", letterSpacing: 0.5, textTransform: "uppercase", marginBottom: 10 }}>Tags</div>
                    <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                      {testCase.tags.map(tag => (
                        <span key={tag} style={{ padding: "5px 10px", borderRadius: 5, background: "#f3f4f6", border: "1px solid #d1d5db", fontSize: 11.5, fontWeight: 500, color: "#4b5563" }}>{tag}</span>
                      ))}
                    </div>
                  </div>
                )}
              </div>

              {/* Footer */}
              <div style={{ background: "#f9fafb", padding: "16px 28px", borderTop: "1px solid #e5e7eb", display: "flex", alignItems: "center", justifyContent: "space-between" }}>
                <div style={{ fontSize: 12, color: "#6b7280" }}>
                  Automation Feasible: <span style={{ fontWeight: 700, color: testCase.automationFeasible === "Yes" ? "#059669" : "#dc2626" }}>{testCase.automationFeasible}</span>
                  {testCase.severity && <span style={{ marginLeft: 16 }}>Severity: <span style={{ fontWeight: 700, color: "#111827" }}>{testCase.severity}</span></span>}
                </div>
                <button onClick={() => setTestDetailModal(null)} style={{ padding: "9px 24px", borderRadius: 6, border: "none", cursor: "pointer", background: "#0078d4", color: "#ffffff", fontWeight: 700, fontSize: 13, transition: "background 0.2s" }}>
                  Close
                </button>
              </div>
            </div>
          </div>
        );
      })()}

      {/* Footer with WinWire Branding */}
      <div style={{ 
        marginTop: "auto", 
        padding: "10px 20px", 
        background: "linear-gradient(135deg, #f8fafc 0%, #eef2ff 100%)", 
        borderTop: "1px solid #e5e7eb",
        display: "flex",
        alignItems: "center",
        justifyContent: "center"
      }}>
        {/* Center - WinWire Branding with Copyright */}
        <div style={{ 
          display: "flex", 
          flexDirection: "column",
          alignItems: "center", 
          gap: "10px"
        }}>
          {/* WinWire Logo Row */}
          <div style={{ 
            display: "flex", 
            alignItems: "center", 
            gap: "14px",
            padding: "8px 18px",
            background: "#ffffff",
            borderRadius: "8px",
            boxShadow: "0 1px 3px rgba(0,0,0,0.05)",
            border: "1px solid #e5e7eb"
          }}>
            {/* WinWire Logo with separate colors */}
            <div style={{ 
              fontWeight: 800, 
              fontSize: "16px", 
              fontStyle: "italic",
              letterSpacing: "-0.5px",
              display: "flex",
              fontFamily: "'Arial Narrow', 'Arial', 'Helvetica Condensed', sans-serif"
            }}>
              <span style={{ color: "#004B87" }}>Win</span>
              <span style={{ color: "#FF5733" }}>Wire</span>
            </div>
            
            {/* Divider */}
            <div style={{ 
              width: "1px", 
              height: "20px", 
              background: "#d1d5db" 
            }}></div>
            
            {/* Private & Confidential Badge */}
            <div style={{ 
              display: "flex", 
              alignItems: "center", 
              gap: "6px",
              padding: "5px 10px",
              background: "linear-gradient(135deg, #fef3c7 0%, #fed7aa 100%)",
              borderRadius: "6px",
              border: "1px solid #fcd34d"
            }}>
              <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="#92400e" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
                <path d="M7 11V7a5 5 0 0110 0v4"/>
              </svg>
              <span style={{ 
                fontSize: "11px", 
                fontWeight: 600, 
                color: "#92400e",
                letterSpacing: "0.3px"
              }}>
                Private & Confidential
              </span>
            </div>
          </div>

          {/* Copyright Text Below */}
          <div style={{ 
            fontSize: 10, 
            color: "#9ca3af", 
            lineHeight: 1.3, 
            fontWeight: 500,
            textAlign: "center"
          }}>
            RAG TestGen © 2026 • <span style={{ color: "#6b7280", fontWeight: 600 }}>Powered by AI & FastAPI</span>
          </div>
        </div>
      </div>

      {/* Query Variance Modal - Available from all pages */}
      {varianceModalOpen && (
        <div style={{ position: "fixed", top: 0, left: 0, right: 0, bottom: 0, background: "rgba(0,0,0,0.6)", display: "flex", alignItems: "center", justifyContent: "center", zIndex: 10000, padding: 20 }}>
          <div style={{ background: "#FFFFFF", borderRadius: 16, width: "100%", maxWidth: 700, maxHeight: "90vh", overflow: "auto", boxShadow: "0 20px 50px rgba(0,0,0,0.4)" }}>
            {/* Header */}
            <div style={{ padding: "24px 28px", borderBottom: "1px solid #E5E7EB", background: "linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)" }}>
              <h3 style={{ margin: 0, fontSize: 20, fontWeight: 800, color: "#ffffff" }}>🔀 Query Variance Generator</h3>
              <p style={{ margin: "6px 0 0 0", fontSize: 13, color: "#dbeafe" }}>Generate semantic variations for RAG robustness testing</p>
            </div>
            
            {/* Content */}
            <div style={{ padding: "24px 28px" }}>
              {/* Test Data Display */}
              <div style={{ marginBottom: 20 }}>
                <label style={{ display: "block", fontSize: 12, fontWeight: 700, color: "#374151", marginBottom: 8 }}>📝 Original Test Data</label>
                <div style={{ 
                  padding: "14px 16px", 
                  background: "#f9fafb", 
                  border: "2px solid #e5e7eb", 
                  borderRadius: 10,
                  fontSize: 14,
                  color: "#111827",
                  fontWeight: 500,
                  lineHeight: 1.6
                }}>
                  {currentTestForVariance?.test_data || currentTestForVariance?.sample_data || currentTestForVariance?.sample_test_data || currentTestForVariance?.sampleData || "No test data available"}
                </div>
              </div>
              
              {/* Generate Button */}
              <div style={{ marginBottom: 20 }}>
                <button
                  onClick={async () => {
                    console.log('🔀 Generate Variance clicked');
                    console.log('🔍 Current test:', currentTestForVariance);
                    console.log('🔍 Test data:', currentTestForVariance?.test_data || currentTestForVariance?.sample_test_data);
                    
                    setIsGeneratingVariance(true);
                    try {
                      const testData = currentTestForVariance?.test_data || currentTestForVariance?.sample_test_data || currentTestForVariance?.sample_data || "";
                      
                      console.log('📤 Sending to API:', {
                        test_data: testData,
                        category: currentTestForVariance?.category || "",
                        count: 5
                      });
                      
                      const response = await fetch('http://localhost:5000/api/generate-variance', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                          test_data: testData,
                          category: currentTestForVariance?.category || "",
                          count: 5
                        })
                      });
                      
                      console.log('📥 Response status:', response.status);
                      
                      if (response.ok) {
                        const data = await response.json();
                        console.log('✅ Received variants:', data);
                        setQueryVariants(data.variants || []);
                        
                        // Update the test case with new variants
                        const updatedTests = generatedTests.map(t => 
                          t.id === currentTestForVariance?.id 
                            ? { ...t, query_variants: data.variants }
                            : t
                        );
                        setGeneratedTests(updatedTests);
                      } else {
                        const errorText = await response.text();
                        console.error('❌ API Error:', errorText);
                        alert(`API Error: ${response.status} - ${errorText}`);
                      }
                    } catch (error) {
                      console.error('❌ Error generating variances:', error);
                      alert(`Failed to generate variances: ${error.message}`);
                    } finally {
                      setIsGeneratingVariance(false);
                    }
                  }}
                  disabled={isGeneratingVariance}
                  style={{ 
                    width: "100%",
                    padding: "14px 20px", 
                    background: isGeneratingVariance 
                      ? "#9ca3af" 
                      : "linear-gradient(135deg, #8b5cf6 0%, #7c3aed 100%)", 
                    color: "#ffffff", 
                    border: "none", 
                    borderRadius: 10, 
                    fontWeight: 700, 
                    fontSize: 14, 
                    cursor: isGeneratingVariance ? "not-allowed" : "pointer",
                    boxShadow: "0 4px 12px rgba(139,92,246,0.3)",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                    gap: 10
                  }}>
                  {isGeneratingVariance ? (
                    <>
                      <div style={{ width: 16, height: 16, border: "2px solid #fff", borderTop: "2px solid transparent", borderRadius: "50%", animation: "spin 0.8s linear infinite" }}></div>
                      Generating...
                    </>
                  ) : (
                    <>
                      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                        <polyline points="16 18 22 12 16 6"></polyline>
                        <polyline points="8 6 2 12 8 18"></polyline>
                      </svg>
                      Generate Semantic Variations
                    </>
                  )}
                </button>
              </div>
              
              {/* Variants Display */}
              {queryVariants && queryVariants.length > 0 && (
                <div>
                  <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 12 }}>
                    <label style={{ fontSize: 12, fontWeight: 700, color: "#374151" }}>🎯 Generated Variants ({queryVariants.length})</label>
                    <span style={{ 
                      padding: "4px 10px", 
                      background: "#dcfce7", 
                      color: "#065f46", 
                      borderRadius: 6, 
                      fontSize: 11, 
                      fontWeight: 700 
                    }}>
                      {queryVariants.length} variations
                    </span>
                  </div>
                  <div style={{ 
                    display: "flex", 
                    flexDirection: "column", 
                    gap: 10,
                    maxHeight: "300px",
                    overflow: "auto",
                    padding: "12px",
                    background: "#f9fafb",
                    borderRadius: 10,
                    border: "1px solid #e5e7eb"
                  }}>
                    {queryVariants.map((variant, idx) => (
                      <div 
                        key={idx}
                        style={{ 
                          padding: "12px 14px", 
                          background: "#ffffff", 
                          border: "1px solid #e5e7eb", 
                          borderRadius: 8,
                          fontSize: 13,
                          color: "#374151",
                          lineHeight: 1.6,
                          display: "flex",
                          alignItems: "flex-start",
                          gap: 10
                        }}>
                        <span style={{ 
                          display: "inline-block",
                          minWidth: "24px",
                          height: "24px",
                          background: "linear-gradient(135deg, #3b82f6 0%, #2563eb 100%)",
                          color: "#fff",
                          borderRadius: "50%",
                          fontSize: 11,
                          fontWeight: 700,
                          display: "flex",
                          alignItems: "center",
                          justifyContent: "center",
                          flexShrink: 0
                        }}>
                          {idx + 1}
                        </span>
                        <div style={{ flex: 1, paddingTop: "2px" }}>{variant}</div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
              
              {/* Info Box */}
              <div style={{ marginTop: 20, padding: "16px 18px", background: "#eff6ff", border: "1px solid #bfdbfe", borderRadius: 10 }}>
                <div style={{ fontSize: 12, fontWeight: 700, color: "#1e40af", marginBottom: 6 }}>💡 About Query Variance</div>
                <ul style={{ margin: 0, paddingLeft: 20, fontSize: 11, color: "#1e3a8a", lineHeight: 1.7 }}>
                  <li>Tests RAG system's ability to handle different phrasings</li>
                  <li>Validates semantic search robustness</li>
                  <li>Ensures consistent retrieval across query variations</li>
                  <li>Improves test coverage for production scenarios</li>
                </ul>
              </div>
            </div>
            
            {/* Footer */}
            <div style={{ padding: "16px 28px", borderTop: "1px solid #E5E7EB", display: "flex", gap: 12, justifyContent: "flex-end", background: "#f9fafb" }}>
              <button
                onClick={() => {
                  setVarianceModalOpen(false);
                  setCurrentTestForVariance(null);
                }}
                style={{ padding: "10px 24px", background: "#ffffff", color: "#374151", border: "2px solid #d1d5db", borderRadius: 8, fontWeight: 600, fontSize: 13, cursor: "pointer" }}>
                Close
              </button>
            </div>
          </div>
        </div>
      )}

    </div>
  );
}
