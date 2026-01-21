(function () {
  const RENDER_EVENT = "streamlit:render";
  const listeners = new Map();

  function addEventListener(type, callback) {
    if (!listeners.has(type)) {
      listeners.set(type, new Set());
    }
    listeners.get(type).add(callback);
  }

  function removeEventListener(type, callback) {
    const set = listeners.get(type);
    if (!set) {
      return;
    }
    set.delete(callback);
  }

  function dispatchEvent(type, event) {
    const set = listeners.get(type);
    if (!set) {
      return;
    }
    set.forEach((callback) => {
      callback(event);
    });
  }

  function sendMessage(type, payload) {
    window.parent.postMessage(
      {
        isStreamlitMessage: true,
        type,
        ...payload,
      },
      "*"
    );
  }

  function setComponentReady() {
    sendMessage("streamlit:componentReady", { apiVersion: 1 });
  }

  function setFrameHeight(height) {
    const finalHeight = Number.isFinite(height)
      ? height
      : document.documentElement.scrollHeight || document.body.scrollHeight;
    sendMessage("streamlit:setFrameHeight", { height: finalHeight });
  }

  function setComponentValue(value) {
    sendMessage("streamlit:setComponentValue", { value });
  }

  window.addEventListener("message", (event) => {
    const data = event.data;
    if (!data || !data.isStreamlitMessage) {
      return;
    }
    if (data.type === RENDER_EVENT) {
      dispatchEvent(RENDER_EVENT, { detail: data });
    }
  });

  window.Streamlit = {
    RENDER_EVENT,
    events: {
      addEventListener,
      removeEventListener,
    },
    setComponentReady,
    setFrameHeight,
    setComponentValue,
  };
})();
