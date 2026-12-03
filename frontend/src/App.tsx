import { useState } from 'react';

type TestCase = {
  test_case_id: string;
  requirement_traceability_ref: string;
  test_scenario: string;
  test_case_description: string;
  preconditions: string;
  test_steps: string;
  test_data: string;
  expected_results: string;
  priority: 'Critical' | 'High' | 'Medium' | 'Low';
  priority_explanation: string;
  test_type: string;
  educational_why_note: string;
};

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/$/, '');
const testTypes = ['Positive Testing', 'Negative Testing', 'Boundary Value Analysis', 'Equivalence Partitioning', 'Edge Case Testing', 'Validation Testing'];

export default function App() {
  const [dark, setDark] = useState(false);
  const [requirement, setRequirement] = useState('');
  const [moduleName, setModuleName] = useState('');
  const [appType, setAppType] = useState('Web Application');
  const [coverage, setCoverage] = useState('Standard');
  const [selected, setSelected] = useState<string[]>(testTypes);
  const [cases, setCases] = useState<TestCase[]>([]);
  const [notice, setNotice] = useState('');
  const [model, setModel] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  async function generate() {
    setError('');
    setCases([]);
    if (requirement.trim().length < 30) {
      setError('Requirement must contain at least 30 characters.');
      return;
    }
    if (requirement.length > 15000) {
      setError('Requirement must not exceed 15,000 characters.');
      return;
    }
    if (!selected.length) {
      setError('Select at least one test type.');
      return;
    }
    setBusy(true);
    try {
      const response = await fetch(`${API_BASE_URL}/api/generate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          requirement_text: requirement,
          module_name: moduleName || null,
          application_type: appType,
          coverage,
          test_types: selected,
        }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || 'API error');
      setCases(data.test_cases);
      setNotice(data.notice);
      setModel(data.model || 'Gemini');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to connect to the API.');
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className={dark ? 'app dark' : 'app'}>
      <nav>
        <strong>◈ TestCraft AI</strong>
        <button onClick={() => setDark(!dark)}>{dark ? 'Light' : 'Dark'} mode</button>
      </nav>
      <header>
        <small>QA PRODUCTIVITY WORKSPACE</small>
        <h1>Turn requirements into <em>test-ready thinking.</em></h1>
        <p>Generate structured manual test cases with Google Gemini. Human QA review stays at the center.</p>
      </header>
      <section className="layout">
        <article className="panel">
          <h2>01 · Requirement input</h2>
          <label>Module / feature name</label>
          <input value={moduleName} onChange={e => setModuleName(e.target.value)} placeholder="e.g. User Authentication" />
          <label>Application type</label>
          <select value={appType} onChange={e => setAppType(e.target.value)}>
            <option>Web Application</option><option>Mobile Application</option><option>REST API</option>
          </select>
          <label>Requirement / user story</label>
          <textarea rows={9} value={requirement} onChange={e => setRequirement(e.target.value)} placeholder="Paste requirement or acceptance criteria..." />
          <small>{requirement.length.toLocaleString()} / 15,000 characters</small>
          <label>Coverage</label>
          <select value={coverage} onChange={e => setCoverage(e.target.value)}>
            <option>Standard</option><option>Comprehensive</option>
          </select>
          <label>Test types</label>
          {testTypes.map(type => (
            <label className="check" key={type}>
              <input type="checkbox" checked={selected.includes(type)} onChange={e => setSelected(current => e.target.checked ? [...current, type] : current.filter(item => item !== type))} />
              {type}
            </label>
          ))}
          {error && <p className="error">{error}</p>}
          <button className="primary" disabled={busy || !selected.length} onClick={generate}>
            {busy ? 'Generating with Gemini...' : '✦ Generate test cases'}
          </button>
          <p className="hint">Your requirement is sent to Google Gemini through the backend. Do not submit secrets or personal data.</p>
        </article>
        <article className="panel">
          <h2>02 · Generated test cases ({cases.length})</h2>
          {!cases.length ? <p className="empty">Your AI-generated test cases will appear here.</p> : (
            <>
              <p className="notice">{notice} · Model: {model}</p>
              {cases.map(testCase => (
                <section className="case" key={testCase.test_case_id}>
                  <div className="case-title"><b>{testCase.test_case_id} · {testCase.test_scenario}</b><span className={`priority priority-${testCase.priority.toLowerCase()}`}>{testCase.priority}</span></div>
                  <p><b>1. Requirement Traceability:</b> {testCase.requirement_traceability_ref}</p>
                  <p><b>2. Test Scenario:</b> {testCase.test_scenario}</p>
                  <p><b>3. Test Case Description:</b> {testCase.test_case_description}</p>
                  <p><b>4. Preconditions:</b> {testCase.preconditions}</p>
                  <p><b>5. Test Steps:</b><br />{testCase.test_steps}</p>
                  <p><b>6. Test Data:</b> {testCase.test_data}</p>
                  <p><b>7. Expected Results:</b> {testCase.expected_results}</p>
                  <p><b>8. Priority:</b> {testCase.priority}</p>
                  <p><b>9. Priority Explanation:</b> {testCase.priority_explanation}</p>
                  <p><b>10. Test Type:</b> {testCase.test_type}</p>
                  <p><b>11. Educational Why Note:</b> {testCase.educational_why_note}</p>
                  <small>12-field contract includes Test Case ID: {testCase.test_case_id}</small>
                </section>
              ))}
              <p className="warning">Human review required. Verify traceability, assumptions, test data, priority, and expected results before approval.</p>
            </>
          )}
        </article>
      </section>
      <footer>TestCraft AI · Phase 2 · Gemini integration · Session-only · No database</footer>
    </main>
  );
}
