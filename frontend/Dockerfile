# Frontend del portal (RNF-30). Salida standalone de Next.js.
FROM node:24-alpine AS deps
WORKDIR /srv
COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund

FROM node:24-alpine AS build
WORKDIR /srv
ENV NEXT_TELEMETRY_DISABLED=1
COPY --from=deps /srv/node_modules ./node_modules
COPY . .
RUN npm run build

FROM node:24-alpine AS runtime
WORKDIR /srv
ENV NODE_ENV=production NEXT_TELEMETRY_DISABLED=1 PORT=3000 HOSTNAME=0.0.0.0
RUN addgroup -S portal && adduser -S portal -G portal
COPY --from=build --chown=portal:portal /srv/.next/standalone ./
COPY --from=build --chown=portal:portal /srv/.next/static ./.next/static
COPY --from=build --chown=portal:portal /srv/public ./public
USER portal
EXPOSE 3000
HEALTHCHECK --interval=15s --timeout=3s --retries=5 \
  CMD wget -qO- http://127.0.0.1:3000/ >/dev/null || exit 1
CMD ["node", "server.js"]
