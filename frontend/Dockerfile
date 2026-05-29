FROM node:22-slim AS builder

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .

RUN npm run build


FROM nginx:alpine

COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/templates/default.conf.template

# nginx:alpine includes envsubst; templates in /etc/nginx/templates/ are
# rendered to /etc/nginx/conf.d/ at container start by the official entrypoint.
# Override NGINX_BACKEND_URL to point at a different backend (e.g. local dev).
ENV NGINX_BACKEND_URL=http://backend:8000

EXPOSE 8080
