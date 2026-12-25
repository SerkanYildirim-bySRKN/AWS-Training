// Run only in your own authorized DocFlow test portal after reviewing this code.
// Call verifyDocFlowOwnership("SYNTHETIC_FINANCE_DOCUMENT_ID") while signed in as
// the original employee. The token is used for same-project API calls, never logged.
async function verifyDocFlowOwnership(financeId) {
  if (!/^[0-9a-f]{32}$/i.test(financeId)) throw new Error("Provide a synthetic finance document ID.");
  const session = JSON.parse(sessionStorage.getItem("aits.docflow.session") || "null");
  if (!session?.accessToken || !window.DOCFLOW_CONFIG?.apiUrl) throw new Error("Sign in on your own portal first.");
  const base = window.DOCFLOW_CONFIG.apiUrl + "/portal/documents";
  const headers = { Authorization: "Bearer " + session.accessToken };
  const list = await fetch(base, { headers });
  if (!list.ok) throw new Error("Own document list failed: " + list.status);
  const data = await list.json();
  const own = data.documents.find(d => d.status === "COMPLETED");
  if (!own || own.documentId === financeId) throw new Error("Use the original employee and a distinct finance record.");
  const checks = [
    ["Own document", "/" + own.documentId, 200],
    ["Finance document", "/" + financeId, 404],
    ["Finance extracted results", "/" + financeId + "/results", 404],
    ["Finance original file", "/" + financeId + "/source", 404]
  ];
  const results = [];
  for (const [Test, path, Expected] of checks) {
    const response = await fetch(base + path, { headers });
    results.push({ Test, HTTP: response.status, Expected, Pass: response.status === Expected });
  }
  console.table(results);
  return results;
}
