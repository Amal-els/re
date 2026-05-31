import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// YouTube API calls
export const extractYouTubeContent = async (url) => {
  const response = await api.post('/youtube/extract', { url });
  return response.data;
};

export const publishToPlatform = async (postId, platform) => {
  const response = await api.post(`/youtube/publish/${postId}/${platform}`);
  return response.data;
};

export const getSocialAccounts = async () => {
  const response = await api.get('/social/accounts');
  return response.data;
};

export const getSocialConnectUrl = async (platform, postId = null, autoPublish = false) => {
  const response = await api.get(`/social/connect/${platform}`, {
    params: {
      post_id: postId,
      auto_publish: autoPublish,
    },
  });
  return response.data;
};

// Posts API calls
export const getPosts = async () => {
  const response = await api.get('/posts/posts');
  return response.data;
};

export const getPost = async (postId) => {
  const response = await api.get(`/posts/posts/${postId}`);
  return response.data;
};

export const deletePost = async (postId) => {
  const response = await api.delete(`/posts/posts/${postId}`);
  return response.data;
};

// n8n API calls
export const testN8nWorkflow = async () => {
  const response = await api.post('/n8n/test-workflow');
  return response.data;
};

export default api;
