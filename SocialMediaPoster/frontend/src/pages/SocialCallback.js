import React, { useEffect, useState } from 'react';
import { Alert, Spinner } from 'react-bootstrap';
import { useLocation, useNavigate } from 'react-router-dom';

import { publishToPlatform } from '../services/api';

const SocialCallback = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const [message, setMessage] = useState('Finalizing social account connection...');
  const [error, setError] = useState('');

  useEffect(() => {
    const params = new URLSearchParams(location.search);
    const platform = params.get('platform');
    const postId = params.get('post_id');
    const autoPublish = params.get('auto_publish') === '1';
    const callbackError = params.get('error');

    const finish = async () => {
      if (callbackError) {
        setError(callbackError);
        return;
      }

      if (autoPublish && platform && postId) {
        setMessage(`Connected ${platform}. Publishing now...`);
        try {
          await publishToPlatform(postId, platform);
          navigate(`/?platform=${platform}&published=1`, { replace: true });
          return;
        } catch (err) {
          setError(err.response?.data?.detail?.message || err.response?.data?.detail || 'Connected account, but automatic publish failed.');
          return;
        }
      }

      navigate(`/?platform=${platform}&connected=1`, { replace: true });
    };

    finish();
  }, [location.search, navigate]);

  return (
    <div className="py-5 text-center">
      {!error && (
        <>
          <Spinner animation="border" className="mb-3" />
          <p>{message}</p>
        </>
      )}
      {error && <Alert variant="danger">{error}</Alert>}
    </div>
  );
};

export default SocialCallback;
