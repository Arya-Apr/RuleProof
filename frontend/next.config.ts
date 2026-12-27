import type { NextConfig } from "next";

const config: NextConfig = {
  // Copies only the files the server needs, which keeps the Docker image small.
  output: "standalone",
  poweredByHeader: false,
};

export default config;
