const form = document.querySelector("#complaint-form");
const complaintInput = document.querySelector("#complaint");
const generateButton = document.querySelector("#generate-button");
const statusMessage = document.querySelector("#status-message");
const replySection = document.querySelector("#reply-section");
const replyText = document.querySelector("#reply-text");

function showStatus(message, kind = "") {
  statusMessage.textContent = message;
  statusMessage.className = `status-message ${kind}`.trim();
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  generateButton.disabled = true;
  replySection.hidden = true;
  showStatus("Writing a reply...");

  try {
    const response = await fetch("/api/reply", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ complaint: complaintInput.value }),
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || "Could not generate a reply.");
    }
    replyText.textContent = data.reply;
    replySection.hidden = false;
    showStatus("Draft ready. Please review it before sending.", "success");
  } catch (error) {
    showStatus(error.message || "Could not generate a reply. Please try again.", "error");
  } finally {
    generateButton.disabled = false;
  }
});
