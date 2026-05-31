import React, { useState } from 'react';
import { Card, Button, Badge, Alert, Spinner } from 'react-bootstrap';
import { publishToPlatform } from '../services/api';

const PostPreview = ({ postData, onPublish }) => {
  const [publishing, setPublishing] = useState({});
  const [publishErrors, setPublishErrors] = useState({});

  const handlePublish = async (platform) => {
    setPublishing(prev => ({ ...prev, [platform]: true }));
    setPublishErrors(prev => ({ ...prev, [platform]: null }));

    try {
      const result = await publishToPlatform(postData.post_id, platform);
      if (result.status === 'manual_required' && result.fallback_url) {
        window.open(result.fallback_url, '_blank', 'noopener,noreferrer');
        onPublish(platform, result);
        return;
      }
      onPublish(platform, result);
    } catch (err) {
      const detail = err.response?.data?.detail;
      if (err.response?.status === 409 && detail?.auth_url) {
        window.location.href = detail.auth_url;
        return;
      }

      setPublishErrors(prev => ({
        ...prev,
        [platform]: detail?.message || detail || 'Failed to publish'
      }));
    } finally {
      setPublishing(prev => ({ ...prev, [platform]: false }));
    }
  };

  const getPlatformIcon = (platform) => {
    const icons = {
      linkedin: 'LI',
      instagram: 'IG',
      twitter: 'X'
    };
    return icons[platform] || 'SM';
  };

  const getPlatformColor = (platform) => {
    const colors = {
      linkedin: 'primary',
      instagram: 'danger',
      twitter: 'dark'
    };
    return colors[platform] || 'secondary';
  };

  return (
    <div className="row g-4">
      {postData.generated_content.map((platformPost) => (
        <div key={platformPost.platform} className="col-xl-4 col-md-6">
          <Card className="platform-card h-100">
            <Card.Header className="platform-card-header">
              <div className="d-flex justify-content-between align-items-center gap-3">
                <div className="platform-meta">
                  <span className={`platform-icon platform-icon-${platformPost.platform}`}>
                    {getPlatformIcon(platformPost.platform)}
                  </span>
                  <div>
                    <h6 className="mb-0 text-capitalize">{platformPost.platform}</h6>
                    <small>Ready for review</small>
                  </div>
                </div>
                <Badge bg={getPlatformColor(platformPost.platform)} className="status-pill">
                  {platformPost.status}
                </Badge>
              </div>
            </Card.Header>

            {platformPost.visual_url && (
              <Card.Img
                variant="top"
                src={platformPost.visual_url}
                alt={`${platformPost.platform} visual`}
                className="platform-visual"
              />
            )}

            <Card.Body className="platform-card-body">
              <Card.Text className="platform-copy">
                {platformPost.content_text}
              </Card.Text>

              {publishErrors[platformPost.platform] && (
                <Alert variant="danger" className="py-2 app-alert-subtle">
                  {publishErrors[platformPost.platform]}
                </Alert>
              )}

              <Button
                variant="success"
                onClick={() => handlePublish(platformPost.platform)}
                disabled={publishing[platformPost.platform] || platformPost.status === 'published'}
                className="w-100 app-button-success"
              >
                {publishing[platformPost.platform] ? (
                  <>
                    <Spinner animation="border" size="sm" className="me-2" />
                    Publishing...
                  </>
                ) : platformPost.status === 'published' ? (
                  'Published'
                ) : (
                  'Publish Now'
                )}
              </Button>
            </Card.Body>
          </Card>
        </div>
      ))}
    </div>
  );
};

export default PostPreview;
