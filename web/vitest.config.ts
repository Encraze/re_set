import { fileURLToPath } from "node:url";

import { configDefaults, defineConfig, mergeConfig } from "vitest/config";

import viteConfig from "./vite.config";

export default mergeConfig(
  viteConfig,
  defineConfig({
    test: {
      environment: "happy-dom",
      globals: true,
      exclude: [...configDefaults.exclude],
      root: fileURLToPath(new URL("./", import.meta.url)),
      coverage: {
        provider: "v8",
        include: ["src/**/*.{ts,vue}"],
        exclude: ["src/**/*.spec.ts", "src/api/schema.d.ts", "src/main.ts"],
        reporter: ["text", "json-summary"],
        reportsDirectory: "coverage",
        thresholds: { lines: 80 },
      },
    },
  }),
);
