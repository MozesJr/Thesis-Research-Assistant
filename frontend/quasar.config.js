import { defineConfig } from "#q-app/wrappers";

export default defineConfig(() => {
  return {
    boot: ["axios"],
    css: ["app.scss"],
    extras: ["roboto-font", "material-icons"],

    build: {
      target: { browser: ["es2022", "firefox115", "chrome115", "safari14"] },
      vueRouterMode: "hash",
    },

    devServer: {
      port: 9000,
      open: false,
      proxy: {
        "/api": {
          target: "http://backend:8000",
          changeOrigin: true,
        },
        "/papers": {
          target: "http://backend:8000",
          changeOrigin: true,
        },
        "/storage": {
          target: "http://backend:8000",
          changeOrigin: true,
        },
      },
    },

    framework: {
      config: {},
      plugins: ["Notify", "Dialog"],
    },
  };
});
