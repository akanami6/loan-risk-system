# RiskGuard 前端 Docker 镜像（多阶段构建）
# Stage 1: 构建
FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# Stage 2: Nginx 生产服务
FROM nginx:1.25-alpine
# 复制构建产物
COPY --from=builder /app/dist /usr/share/nginx/html
# Nginx 配置（SPA 路由支持 + API 代理）
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
