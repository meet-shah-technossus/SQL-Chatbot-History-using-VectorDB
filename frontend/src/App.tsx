import { useState, useEffect, useRef } from 'react';
import { intentApi } from './api';
import type { IntentValidationResponse, HealthCheckResponse, ConversationHistoryItem } from './types';
import './App.css';

const EXAMPLE_QUESTIONS = [
  { type: 'Valid', text: "Give me summary of feedbacks for last 15 days" },
  { type: 'Follow-up', text: 'Why were users unhappy?' },
  { type: 'Follow-up', text: 'What about the comments?' },
  { type: 'Valid', text: 'Show me behaviors with negative sentiment' },
  { type: 'Valid', text: 'List all feedbacks from the last month' },
  { type: 'Invalid', text: "What's the weather today?" },
  { type: 'Invalid', text: 'Show me all user passwords' },
];

function App() {
  const [question, setQuestion] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<IntentValidationResponse | null>(null);
  const [health, setHealth] = useState<HealthCheckResponse | null>(null);
  const [healthLoading, setHealthLoading] = useState(true);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [conversationHistory, setConversationHistory] = useState<ConversationHistoryItem[]>([]);

  // Create a ref to hold the latest sessionId for immediate access
  const sessionIdRef = useRef<string | null>(null);

  // Keep ref in sync with state
  useEffect(() => {
    sessionIdRef.current = sessionId;
    console.log(`[FRONTEND DEBUG] SessionId state updated to: ${sessionId}`);
  }, [sessionId]);

  useEffect(() => {
    checkHealth();
  }, []);

  // Debug sessionId changes
  useEffect(() => {
    console.log(`[FRONTEND DEBUG] SessionId changed to: ${sessionId}`);
  }, [sessionId]);

  const checkHealth = async () => {
    setHealthLoading(true);
    try {
      const healthData = await intentApi.healthCheck();
      setHealth(healthData);
    } catch (error) {
      console.error('Health check failed:', error);
    } finally {
      setHealthLoading(false);
    }
  };

  const handleValidate = async () => {
    if (!question.trim()) return;

    setLoading(true);
    setResult(null);

    try {
      // Use ref for immediate access to latest sessionId
      const currentSessionId = sessionIdRef.current;
      console.log(`[FRONTEND DEBUG] Current sessionId (ref): ${currentSessionId}`);
      console.log(`[FRONTEND DEBUG] Current sessionId (state): ${sessionId}`);
      console.log(`[FRONTEND DEBUG] Conversation history length: ${conversationHistory.length}`);
      
      const requestPayload = { 
        question,
        sessionId: currentSessionId || undefined 
      };
      console.log(`[FRONTEND DEBUG] Request payload:`, requestPayload);
      
      const response = await intentApi.validateIntent(requestPayload);
      setResult(response);
      
      console.log(`[FRONTEND DEBUG] Response session_id: ${response.sessionId}`);
      console.log(`[FRONTEND DEBUG] Response valid: ${response.isValid}, intent: ${response.intentType}`);
      
      // Update both state and ref immediately
      setSessionId(response.sessionId);
      sessionIdRef.current = response.sessionId;
      
      console.log(`[FRONTEND DEBUG] Updated sessionId to: ${response.sessionId}`);
      
      // Add to local history for display
      setConversationHistory(prev => [...prev, {
        question: response.userQuestion,
        isValid: response.isValid,
        intentType: response.intentType,
        targetEntity: response.targetEntity,
        filters: response.filters,
        timestamp: response.requestTimestamp  // Use server timestamp
      }]);
      
    } catch (error: any) {
      console.error('Validation failed:', error);
      alert(`Error: ${error.response?.data?.detail || error.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleNewSession = () => {
    const currentSessionId = sessionIdRef.current;
    if (currentSessionId && conversationHistory.length > 0) {
      if (!confirm('Start a new conversation? This will clear your current session.')) {
        return;
      }
      intentApi.clearSession(currentSessionId).catch(console.error);
    }
    setSessionId(null);
    sessionIdRef.current = null;
    setConversationHistory([]);
    setQuestion('');
    setResult(null);
    console.log('[FRONTEND DEBUG] Session cleared - starting fresh');
  };

  const handleExampleClick = (exampleText: string) => {
    setQuestion(exampleText);
  };

  const getStatusClassName = (isValid: boolean) => {
    return isValid ? 'result-valid' : 'result-invalid';
  };

  const getConfidenceBadge = (score?: number | null) => {
    if (score === null || score === undefined) return null;
    
    let level = 'low';
    let className = 'badge-low';
    
    if (score >= 0.8) {
      level = 'high';
      className = 'badge-high';
    } else if (score >= 0.5) {
      level = 'medium';
      className = 'badge-medium';
    }
    
    return <span className={`result-badge ${className}`}>
      Confidence: {level} ({(score * 100).toFixed(0)}%)
    </span>;
  };

  const formatFilters = (filters?: Record<string, any> | null) => {
    if (!filters || Object.keys(filters).length === 0) return 'None';
    return JSON.stringify(filters, null, 2);
  };

  return (
    <div className="app">
      <header className="header">
        <h1>🧠 Intent Detection POC</h1>
        <p>Vector-Based Semantic Question Validation</p>
      </header>

      <div className="status-bar">
        <div className="status-card">
          <h3>.NET API</h3>
          <p className={healthLoading ? '' : health ? 'status-healthy' : 'status-error'}>
            {healthLoading ? 'Checking...' : health ? '✓ Healthy' : '✗ Offline'}
          </p>
        </div>
        <div className="status-card">
          <h3>Python ML</h3>
          <p className={healthLoading ? '' : health ? 'status-healthy' : 'status-error'}>
            {healthLoading ? 'Checking...' : health ? '✓ Healthy' : '✗ Offline'}
          </p>
        </div>
        <div className="status-card">
          <h3>Vector Store</h3>
          <p>{healthLoading ? '...' : health?.vectorStoreChunks || 0} chunks</p>
        </div>
        <div className="status-card">
          <h3>Conversation</h3>
          <p>{conversationHistory.length} question{conversationHistory.length !== 1 ? 's' : ''}</p>
        </div>
      </div>

      <div className="main-section">
        {sessionId && (
          <div className="session-info">
            <span>Session: {sessionId.substring(0, 8)}... (Length: {conversationHistory.length})</span>
            <button 
              className="button button-small button-secondary" 
              onClick={handleNewSession}
              disabled={loading}
            >
              New Session
            </button>
            <button 
              className="button button-small button-secondary" 
              onClick={() => {
                console.log('[DEBUG] Current state:', { 
                  sessionId, 
                  sessionIdRef: sessionIdRef.current, 
                  historyLength: conversationHistory.length 
                });
              }}
              disabled={loading}
            >
              Debug State
            </button>
          </div>
        )}
        
        <div className="input-section">
          <label className="input-label" htmlFor="question">
            Enter your question:
          </label>
          <textarea
            id="question"
            className="textarea"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder={conversationHistory.length > 0 
              ? "Ask a follow-up question or start fresh..." 
              : "e.g., Give me summary of feedbacks for last 15 days"}
            disabled={loading}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && e.ctrlKey && !loading && question.trim()) {
                handleValidate();
              }
            }}
          />
          <div className="button-group">
            <button 
              className="button" 
              onClick={handleValidate} 
              disabled={loading || !question.trim()}
            >
              {loading ? 'Validating...' : conversationHistory.length > 0 ? 'Continue Conversation' : 'Validate Intent'}
            </button>
            <button 
              className="button button-secondary" 
              onClick={() => setQuestion('')}
              disabled={loading}
            >
              Clear Input
            </button>
          </div>
          <p className="hint">💡 Tip: Ctrl+Enter to submit</p>
        </div>

        {loading && (
          <div className="loading">
            <p>🔍 Performing semantic search and intent classification...</p>
            {conversationHistory.length > 0 && (
              <p style={{ fontSize: '0.9em', opacity: 0.8 }}>
                Using conversation context from {conversationHistory.length} previous question(s)
              </p>
            )}
          </div>
        )}

        {conversationHistory.length > 0 && (
          <div className="conversation-history">
            <h3>Conversation History</h3>
            <div className="history-items">
              {conversationHistory.map((item, idx) => (
                <div key={idx} className={`history-item ${item.isValid ? 'history-valid' : 'history-invalid'}`}>
                  <div className="history-number">Q{idx + 1}</div>
                  <div className="history-content">
                    <div className="history-question">{item.question}</div>
                    <div className="history-meta">
                      <span className="history-badge">{item.intentType}</span>
                      {item.targetEntity && <span className="history-detail">→ {item.targetEntity}</span>}
                      {item.filters && Object.keys(item.filters).length > 0 && (
                        <span className="history-detail">
                          {Object.entries(item.filters).map(([k, v]) => `${k}: ${v}`).join(', ')}
                        </span>
                      )}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {result && (
          <div className={`result-card ${getStatusClassName(result.isValid)}`}>
            <div className="result-header">
              <div className={`result-status ${getStatusClassName(result.isValid)}`}>
                {result.isValid ? 'VALID' : 'INVALID'}
              </div>
              {getConfidenceBadge(result.confidenceScore)}
            </div>

            <div className="result-question">
              "{result.userQuestion}"
            </div>

            {result.conversationContext && (
              <div className="conversation-context">
                <strong>📝 Using Context:</strong>
                <pre>{result.conversationContext}</pre>
              </div>
            )}

            <div className="result-row">
              <div className="result-label">Intent Type:</div>
              <div className="result-value">{result.intentType}</div>
            </div>

            {result.targetEntity && (
              <div className="result-row">
                <div className="result-label">Target Entity:</div>
                <div className="result-value">{result.targetEntity}</div>
              </div>
            )}

            {result.filters && Object.keys(result.filters).length > 0 && (
              <div className="result-row">
                <div className="result-label">Filters:</div>
                <div className="result-value">
                  <pre>{formatFilters(result.filters)}</pre>
                </div>
              </div>
            )}

            {result.reasonIfInvalid && (
              <div className="result-row">
                <div className="result-label">Reason:</div>
                <div className="result-value">{result.reasonIfInvalid}</div>
              </div>
            )}

            <div className="result-row">
              <div className="result-label">⏰ Request Timestamp:</div>
              <div className="result-value">{result.requestTimestamp}</div>
            </div>

            <div className="result-row">
              <div className="result-label">Retrieved Chunks:</div>
              <div className="result-value">{result.retrievedChunks}</div>
            </div>

            <div className="result-row">
              <div className="result-label">Top Sources:</div>
              <div className="result-value">
                <ul className="sources-list">
                  {result.topSources.slice(0, 3).map((source, idx) => (
                    <li key={idx}>• {source}</li>
                  ))}
                </ul>
              </div>
            </div>
          </div>
        )}
      </div>

      <div className="main-section examples">
        <h3>Example Questions (Click to Try)</h3>
        <div className="examples-grid">
          {EXAMPLE_QUESTIONS.map((example, idx) => (
            <div 
              key={idx} 
              className="example-card"
              onClick={() => handleExampleClick(example.text)}
            >
              <div className="example-type">{example.type}</div>
              <div className="example-text">"{example.text}"</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

export default App;
