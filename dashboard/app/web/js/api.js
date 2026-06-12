export async function api(path, options) {
  const requestOptions = withAuth(options);
  const response = await fetch(path, requestOptions);
  if (!response.ok) {
    throw new Error(await response.text());
  }
  return response.json();
}

function withAuth(options = {}) {
  const token = localStorage.getItem("dashboard_api_token");
  if (!token) {
    return options;
  }

  return {
    ...options,
    headers: {
      ...(options.headers || {}),
      Authorization: `Bearer ${token}`
    }
  };
}

export async function loadPublicConfig() {
  try {
    return await api("/config");
  } catch (error) {
    return {
      weather_display_name: "Concepcion",
      refresh_seconds: 3
    };
  }
}
