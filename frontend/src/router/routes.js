const routes = [
  {
    path: "/",
    component: () => import("layouts/MainLayout.vue"),
    children: [
      { path: "", redirect: "/library" },
      { path: "library", component: () => import("pages/PaperLibrary.vue") },
      { path: "paper/:id", component: () => import("pages/PaperDetail.vue") },
      { path: "chat", component: () => import("pages/ChatPage.vue") },
      {
        path: "literature-review",
        component: () => import("pages/LiteratureReview.vue"),
      },
    ],
  },
  {
    path: "/:catchAll(.*)*",
    component: () => import("pages/PaperLibrary.vue"),
  },
];

export default routes;
