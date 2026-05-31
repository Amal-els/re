import React, { useEffect, useState } from 'react';
import { Container, Row, Col, Card, Button, Alert, Badge } from 'react-bootstrap';
import { getSocialAccounts, getSocialConnectUrl, testN8nWorkflow } from '../services/api';

const Settings = () => {
  const [testingN8n, setTestingN8n] = useState(false);
  const [testResult, setTestResult] = useState('');
  const [testError, setTestError] = useState('');
  const [socialAccounts, setSocialAccounts] = useState({});

  useEffect(() => {
    const loadAccounts = async () => {
      try {
        setSocialAccounts(await getSocialAccounts());
      } catch (err) {
        setSocialAccounts({});
      }
    };

    loadAccounts();
  }, []);

  const handleTestN8n = async () => {
    setTestingN8n(true);
    setTestResult('');
    setTestError('');

    try {
      await testN8nWorkflow();
      setTestResult('n8n workflow connection successful.');
    } catch (err) {
      setTestError('Failed to connect to n8n workflow');
    } finally {
      setTestingN8n(false);
    }
  };

  const handleConnect = async (platform) => {
    try {
      const result = await getSocialConnectUrl(platform);
      window.location.href = result.auth_url;
    } catch (err) {
      setTestError(err.response?.data?.detail || `Failed to connect ${platform}`);
    }
  };

  return (
    <Container fluid className="px-0">
      <section className="page-header">
        <span className="eyebrow">Operations</span>
        <h1>Settings and integrations</h1>
        <p>Manage account connections, validate workflow health, and keep your local environment aligned.</p>
      </section>

      <Row className="g-4">
        <Col lg={7}>
          <Card className="feature-card h-100">
            <Card.Header className="feature-card-header">
              <div>
                <span className="section-kicker">Configuration</span>
                <h5 className="mb-1">Backend environment</h5>
                <p className="feature-card-subtitle">These values stay in your backend `.env` and power generation, publishing, and orchestration.</p>
              </div>
            </Card.Header>
            <Card.Body className="feature-card-body">
              <Alert variant="info" className="app-alert-subtle">
                <strong>Important:</strong> Your API keys are stored securely in the backend&apos;s <code>.env</code> file.
                Update the following values before production usage:
              </Alert>

              <ul className="settings-list">
                <li><code>OPENROUTER_API_KEY</code> - For text generation</li>
                <li><code>HUGGINGFACE_API_KEY</code> - For image generation outside debug mode</li>
                <li><code>YOUTUBE_API_KEY</code> - For YouTube video data extraction</li>
                <li><code>N8N_WEBHOOK_URL</code> - For n8n workflow integration</li>
                <li><code>DATABASE_URL</code> - PostgreSQL connection string</li>
              </ul>
            </Card.Body>
          </Card>
        </Col>

        <Col lg={5}>
          <Card className="feature-card h-100">
            <Card.Header className="feature-card-header">
              <div>
                <span className="section-kicker">Accounts</span>
                <h5 className="mb-1">Connected channels</h5>
                <p className="feature-card-subtitle">Reconnect any account before a live publishing run.</p>
              </div>
            </Card.Header>
            <Card.Body className="feature-card-body">
              {['twitter', 'instagram'].map(platform => {
                const account = socialAccounts[platform] || { connected: false };
                return (
                  <div key={platform} className="account-row">
                    <div>
                      <strong className="text-capitalize">{platform === 'twitter' ? 'X / Twitter' : 'Instagram'}</strong>
                      <div>
                        <Badge bg={account.connected ? 'success' : 'secondary'} className="status-pill">
                          {account.connected ? `Connected${account.username ? ` as @${account.username}` : ''}` : 'Not connected'}
                        </Badge>
                      </div>
                    </div>
                    <Button variant={account.connected ? 'outline-primary' : 'primary'} onClick={() => handleConnect(platform)}>
                      {account.connected ? 'Reconnect' : 'Connect'}
                    </Button>
                  </div>
                );
              })}
            </Card.Body>
          </Card>
        </Col>

        <Col lg={6}>
          <Card className="feature-card h-100">
            <Card.Header className="feature-card-header">
              <div>
                <span className="section-kicker">Workflow</span>
                <h5 className="mb-1">n8n health check</h5>
                <p className="feature-card-subtitle">Confirm the app can still reach your workflow endpoint before deeper debugging.</p>
              </div>
            </Card.Header>
            <Card.Body className="feature-card-body">
              <p>Test your n8n workflow connection to ensure everything is set up correctly.</p>

              <Button
                variant="primary"
                onClick={handleTestN8n}
                disabled={testingN8n}
                className="app-button-primary"
              >
                {testingN8n ? 'Testing...' : 'Test n8n Connection'}
              </Button>

              {testResult && (
                <Alert variant="success" className="mt-3 app-alert-subtle">
                  {testResult}
                </Alert>
              )}

              {testError && (
                <Alert variant="danger" className="mt-3 app-alert-subtle">
                  {testError}
                </Alert>
              )}
            </Card.Body>
          </Card>
        </Col>

        <Col lg={6}>
          <Card className="feature-card h-100">
            <Card.Header className="feature-card-header">
              <div>
                <span className="section-kicker">Runbook</span>
                <h5 className="mb-1">Local setup checklist</h5>
                <p className="feature-card-subtitle">Keep these basics in place while you iterate on integrations and UI.</p>
              </div>
            </Card.Header>
            <Card.Body className="feature-card-body">
              <h6>1. Environment Setup</h6>
              <ol>
                <li>Copy <code>.env</code> and add your API keys</li>
                <li>Set up PostgreSQL database</li>
                <li>Install n8n and import the workflow</li>
              </ol>

              <h6>2. Running the Application</h6>
              <pre className="settings-code"><code>cd backend && pip install -r requirements.txt && uvicorn main:app --reload
cd frontend && npm install && npm start</code></pre>

              <h6>3. n8n Workflow</h6>
              <p>Import the workflow from <code>n8n-workflows/repurpose-workflow.json</code></p>
            </Card.Body>
          </Card>
        </Col>
      </Row>
    </Container>
  );
};

export default Settings;
