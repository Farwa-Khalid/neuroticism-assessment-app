// All calls to the backend live here. Components never call fetch directly.

export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

function friendlyDetail(detail) {
  // FastAPI sends a string for most errors and a list for validation errors.
  if (Array.isArray(detail)) {
    return detail
      .map((item) => String(item.msg || "").replace(/^Value error, /, ""))
      .filter(Boolean)
      .join(" ");
  }
  return typeof detail === "string" ? detail : "";
}

async function request(path, options = {}) {
  let response;

  try {
    response = await fetch(`/api${path}`, {
      headers: { "Content-Type": "application/json" },
      ...options,
    });
  } catch {
    throw new ApiError(
      "Cannot reach the server. Please check your connection and try again.",
      0
    );
  }

  if (!response.ok) {
    let message = "";
    try {
      message = friendlyDetail((await response.json()).detail);
    } catch {
      // The body was not JSON. Use the generic message below.
    }
    throw new ApiError(
      message || "Something went wrong. Please try again.",
      response.status
    );
  }

  return response.status === 204 ? null : response.json();
}

export const startSession = () => request("/sessions", { method: "POST" });

export const getSession = (id) => request(`/sessions/${id}`);

export const sendMessage = (id, text) =>
  request(`/sessions/${id}/messages`, {
    method: "POST",
    body: JSON.stringify({ text }),
  });

export const getResult = (id) => request(`/sessions/${id}/result`);

export const endSession = (id) =>
  request(`/sessions/${id}`, { method: "DELETE" });
