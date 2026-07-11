FROM node:18-alpine@sha256:8d6421d663b4c28fd3ebc498332f249011d118945588d0a35cb9bc4b8ca09d9e AS base

WORKDIR /app

COPY package.json package-lock.json* ./
RUN npm install

COPY . .

ENV NEXT_TELEMETRY_DISABLED 1

# Development stage
FROM base AS dev
ENV NODE_ENV=development
CMD ["npm", "run", "dev", "--", "-H", "0.0.0.0"]

# Production stage
FROM base AS prod
ENV NODE_ENV=production
RUN npm run build
CMD ["npm", "start", "--", "-H", "0.0.0.0"]
