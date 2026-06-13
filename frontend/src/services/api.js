import { api } from "boot/axios";

export const PapersAPI = {
  list() {
    return api.get("/papers");
  },
  detail(paperId) {
    return api.get(`/papers/${paperId}`);
  },
  upload(file, onProgress) {
    const formData = new FormData();
    formData.append("file", file);
    return api.post("/papers/upload", formData, {
      headers: { "Content-Type": "multipart/form-data" },
      onUploadProgress: (evt) => {
        if (onProgress && evt.total) {
          onProgress(Math.round((evt.loaded * 100) / evt.total));
        }
      },
    });
  },
  remove(paperId) {
    return api.delete(`/papers/${paperId}`);
  },
};

export const ChatAPI = {
  ask(question, topK = 6, paperId = null) {
    return api.post("/api/chat", { question, top_k: topK, paper_id: paperId });
  },
};

export const LiteratureReviewAPI = {
  generate(paperIds) {
    return api.post("/api/literature-review", { paper_ids: paperIds });
  },
};
