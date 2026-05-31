import React, { useState } from 'react';
import { Form, Button, Alert, Spinner } from 'react-bootstrap';
import { extractYouTubeContent } from '../services/api';

const VideoInput = ({ onContentExtracted }) => {
  const [url, setUrl] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!url.trim()) return;

    setLoading(true);
    setError('');

    try {
      const result = await extractYouTubeContent(url);
      onContentExtracted(result);
      setUrl('');
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to extract video content');
    } finally {
      setLoading(false);
    }
  };

  const isValidYouTubeUrl = (currentUrl) => {
    const youtubeRegex = /^(https?:\/\/)?(www\.)?(youtube\.com\/watch\?v=|youtu\.be\/)/;
    return youtubeRegex.test(currentUrl);
  };

  return (
    <section className="feature-card input-panel mb-4">
      <div className="feature-card-header">
        <div>
          <span className="section-kicker">Source Video</span>
          <h5 className="mb-1">Enter a YouTube URL to generate your campaign</h5>
          <p className="feature-card-subtitle">We&apos;ll extract the context, draft platform copy, and prepare visuals for review.</p>
        </div>
      </div>
      <div className="feature-card-body">
        <Form onSubmit={handleSubmit}>
          <Form.Group className="mb-3">
            <Form.Control
              type="url"
              placeholder="https://www.youtube.com/watch?v=..."
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              isInvalid={url && !isValidYouTubeUrl(url)}
              disabled={loading}
              className="app-input"
            />
            <Form.Control.Feedback type="invalid">
              Please enter a valid YouTube URL
            </Form.Control.Feedback>
          </Form.Group>

          {error && <Alert variant="danger" className="app-alert-subtle">{error}</Alert>}

          <div className="input-panel-footer">
            <div className="input-hint">Supports `youtube.com/watch` and `youtu.be` links.</div>
            <Button
              type="submit"
              variant="primary"
              disabled={loading || !url || !isValidYouTubeUrl(url)}
              className="app-button-primary"
            >
              {loading ? (
                <>
                  <Spinner animation="border" size="sm" className="me-2" />
                  Extracting Content...
                </>
              ) : (
                'Generate Drafts'
              )}
            </Button>
          </div>
        </Form>
      </div>
    </section>
  );
};

export default VideoInput;
