(function () {
  const editor = document.getElementById("visual-editor");
  const form = document.getElementById("post-form");
  const bodyInput = document.getElementById("id_body");
  const fileInput = document.getElementById("inline-image-input");
  const imageTrigger = document.getElementById("image-trigger");
  const uploadStatus = document.getElementById("upload-status");
  let savedRange = null;

  if (!editor || !form || !bodyInput) return;

  function saveSelection() {
    const selection = window.getSelection();
    if (selection.rangeCount && editor.contains(selection.anchorNode)) {
      savedRange = selection.getRangeAt(0);
    }
  }

  function restoreSelection() {
    if (!savedRange) return;
    const selection = window.getSelection();
    selection.removeAllRanges();
    selection.addRange(savedRange);
  }

  editor.addEventListener("keyup", saveSelection);
  editor.addEventListener("mouseup", saveSelection);
  editor.addEventListener("focus", saveSelection);

  document.querySelectorAll("[data-command]").forEach(function (button) {
    button.addEventListener("click", function () {
      editor.focus();
      restoreSelection();
      const command = button.dataset.command;
      let value = button.dataset.value || null;
      if (command === "createLink") {
        value = window.prompt("Masukkan URL tautan:");
        if (!value) return;
      }
      document.execCommand(command, false, value);
      saveSelection();
    });
  });

  imageTrigger.addEventListener("click", function () {
    saveSelection();
    fileInput.click();
  });

  fileInput.addEventListener("change", async function () {
    if (!fileInput.files.length) return;
    uploadStatus.textContent = "Mengunggah gambar...";
    imageTrigger.disabled = true;
    const payload = new FormData();
    payload.append("image", fileInput.files[0]);

    try {
      const response = await fetch(window.cmsEditorConfig.uploadUrl, {
        method: "POST",
        headers: { "X-CSRFToken": window.cmsEditorConfig.csrfToken },
        body: payload
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Upload gagal.");

      editor.focus();
      restoreSelection();
      document.execCommand("insertHTML", false, '<img src="' + data.url + '" alt="">');
      saveSelection();
      uploadStatus.textContent = "Gambar berhasil ditambahkan ke isi artikel.";
    } catch (error) {
      uploadStatus.textContent = error.message;
    } finally {
      imageTrigger.disabled = false;
      fileInput.value = "";
    }
  });

  form.addEventListener("submit", function () {
    bodyInput.value = editor.innerHTML;
  });
})();
