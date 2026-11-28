/**
 * @file Lógica de la interfaz de AI PDF Text Extractor.
 */

"use strict";

const extractForm = document.getElementById("extract-form");
const textArea = document.getElementById("text");
const output = document.getElementById("output");
const extractButton = document.getElementById("extract-button");
const summarizeButton = document.getElementById("summarize-button");

function setOutput(text) {
    output.textContent = text;
}

function showError(message) {
    output.textContent = "Error: " + message;
}

async function readError(response) {
    const data = await response.json().catch(() => ({}));
    return data.detail || "Failed to process the request.";
}

extractForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const formData = new FormData(extractForm);
    if (!formData.get("ocr")) {
        formData.delete("ocr");
    }

    extractButton.disabled = true;
    setOutput("Procesando...");

    try {
        const response = await fetch("/extract_text/", { method: "POST", body: formData });
        if (!response.ok) {
            showError(await readError(response));
            return;
        }
        const data = await response.json();
        textArea.value = data.text;
        setOutput(data.text);
    } catch (error) {
        showError("Failed to process the request.");
    } finally {
        extractButton.disabled = false;
    }
});

summarizeButton.addEventListener("click", async () => {
    const formData = new FormData();
    formData.append("text", textArea.value);

    summarizeButton.disabled = true;
    setOutput("Resumiendo...");

    try {
        const response = await fetch("/summarize/", { method: "POST", body: formData });
        if (!response.ok) {
            showError(await readError(response));
            return;
        }
        const data = await response.json();
        setOutput(data.summary);
    } catch (error) {
        showError("Failed to process the request.");
    } finally {
        summarizeButton.disabled = false;
    }
});
