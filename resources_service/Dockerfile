FROM node:20-alpine

LABEL maintainer="PathWise Team"
LABEL description="Resources Service"

# Set working directory
WORKDIR /app

# Install curl for healthcheck
RUN apk add --no-cache curl

# Copy package files
COPY package*.json ./

# Install dependencies (production only)
RUN npm ci --only=production

# Copy source code
COPY . .

# Expose port (compose sets PORT=8010 — matches local `.env` / dashboard VITE_RESOURCES_API_URL)
EXPOSE 8010

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:8010/health || exit 1

# Run the application
CMD ["node", "server.js"]

