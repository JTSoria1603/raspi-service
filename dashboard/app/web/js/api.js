export async function api(path, options) {
  const response = await fetch(path, options);
  if (!response.ok) {
    throw new Error(await response.text());
  }
  return response.json();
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
