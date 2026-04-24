# ChatGPT / GPT Pro Remote MCP Connector Template

Use this only after you start ReviewFlow Research MCP locally and expose it via HTTPS tunnel.

Name:
ReviewFlow Research MCP

Description:
Read-only access to my local Zotero 7 library, local PDF text snippets, and Elsevier Scopus/ScienceDirect search/full-text APIs for my review-writing workflow. Use Zotero first; use Scopus/ScienceDirect only when local literature is insufficient or when I ask for new retrieval.

Connector URL:
https://YOUR-TUNNEL-HOST/sse/

Authentication:
No authentication for short local testing only. For long-running use, place this behind a private tunnel, OAuth, VPN, or at least an access-token reverse proxy.

Recommended instruction for ChatGPT Project:
You are connected to ReviewFlow Research MCP. For Step 07 and later, first search Zotero; fetch Zotero items and PDF snippets only when needed. If the section lacks enough papers, use Scopus Search to find supplemental candidates and ScienceDirect full text only for papers with entitlements. Do not write to Zotero through MCP. Return DOI/EID/PII and source for every supplemental candidate.
