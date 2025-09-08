# Dockerfile
FROM node:20-alpine
WORKDIR /app
COPY frontend/package.json /app/package.json
RUN npm install --no-audit --silent
COPY frontend /app
EXPOSE 3000
ENV API_BASE=http://localhost:8000
CMD ["node", "server.js"]
