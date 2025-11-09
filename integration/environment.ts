// Add this to your Angular environment files

// src/environments/environment.ts (development)
export const environment = {
  production: false,
  apiUrl: 'http://localhost:8080/api',
  kpiServiceUrl: 'http://localhost:8000/api/kpis'
};

// src/environments/environment.prod.ts (production)
export const environment = {
  production: true,
  apiUrl: 'https://your-domain.com/api',
  kpiServiceUrl: 'https://kpi.your-domain.com/api/kpis'
};
