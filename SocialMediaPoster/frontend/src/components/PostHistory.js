import React, { useState, useEffect } from 'react';
import { Card, Button, Badge, Table, Alert } from 'react-bootstrap';
import { getPosts, deletePost } from '../services/api';

const PostHistory = () => {
  const [posts, setPosts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    loadPosts();
  }, []);

  const loadPosts = async () => {
    try {
      const data = await getPosts();
      setPosts(data);
    } catch (err) {
      setError('Failed to load posts');
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (postId) => {
    if (!window.confirm('Are you sure you want to delete this post?')) return;

    try {
      await deletePost(postId);
      setPosts(posts.filter(post => post.id !== postId));
    } catch (err) {
      setError('Failed to delete post');
    }
  };

  const getStatusBadge = (status) => {
    const variants = {
      pending: 'warning',
      generated: 'info',
      published: 'success',
      failed: 'danger'
    };
    return <Badge bg={variants[status] || 'secondary'}>{status}</Badge>;
  };

  if (loading) {
    return <div className="history-loading text-center">Loading posts...</div>;
  }

  return (
    <Card className="feature-card history-card">
      <Card.Header className="feature-card-header">
        <div>
          <span className="section-kicker">Archive</span>
          <h5 className="mb-1">Recent campaigns</h5>
          <p className="feature-card-subtitle">Track generated drafts, publish status, and outbound links from one place.</p>
        </div>
      </Card.Header>
      <Card.Body className="feature-card-body">
        {error && <Alert variant="danger" className="app-alert-subtle">{error}</Alert>}

        {posts.length === 0 ? (
          <div className="empty-state">
            <strong>No campaigns yet.</strong>
            <span>Create your first social draft from the dashboard above.</span>
          </div>
        ) : (
          <div className="history-table-wrapper">
            <Table responsive hover className="history-table">
              <thead>
                <tr>
                  <th>Video Title</th>
                  <th>Created</th>
                  <th>Status</th>
                  <th>Platforms</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {posts.map((post) => (
                  <tr key={post.id}>
                    <td>
                      <div>
                        <strong>{post.youtube_title || 'Untitled'}</strong>
                        <br />
                        <small className="text-muted text-break">{post.youtube_url}</small>
                      </div>
                    </td>
                    <td>{new Date(post.created_at).toLocaleDateString()}</td>
                    <td>{getStatusBadge(post.status)}</td>
                    <td>
                      {post.platform_posts.map((pp) => (
                        <div key={pp.platform} className="mb-1">
                          <Badge bg={pp.status === 'published' ? 'success' : 'secondary'} className="me-1">
                            {pp.platform}
                          </Badge>
                          {pp.published_url && (
                            <a href={pp.published_url} target="_blank" rel="noopener noreferrer" className="text-decoration-none">
                              View
                            </a>
                          )}
                        </div>
                      ))}
                    </td>
                    <td>
                      <Button
                        variant="outline-danger"
                        size="sm"
                        onClick={() => handleDelete(post.id)}
                      >
                        Delete
                      </Button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </Table>
          </div>
        )}
      </Card.Body>
    </Card>
  );
};

export default PostHistory;
