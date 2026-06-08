import axios from "axios";

const api = axios.create({ baseURL: "http://localhost:8000" });

export const runBriefing = () => api.post("/api/run-briefing/sync");
export const getBriefings = () => api.get("/api/briefings");
export const getBriefing = (id) => api.get(`/api/briefings/${id}`);
export const getEmails = (priority) =>
  api.get("/api/emails", { params: priority ? { priority } : {} });
export const getEmail = (id) => api.get(`/api/emails/${id}`);
export const submitFeedback = (email_id, feedback) =>
  api.post("/api/feedback", { email_id, feedback });
export const getSenders = () => api.get("/api/senders");
export const setVIP = (email, is_vip) =>
  api.post("/api/senders/vip", { email, is_vip });
