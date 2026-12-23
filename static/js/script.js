
document.addEventListener("DOMContentLoaded", () => {

    // ======================================
    // ELEMENT REFERENCES
    // ======================================

    const fileInput = document.getElementById("fileInput");
    const uploadZone = document.getElementById("uploadZone");
    const uploadContent = document.getElementById("uploadContent");

    const selectedFile = document.getElementById("selectedFile");
    const fileName = document.getElementById("fileName");
    const fileSize = document.getElementById("fileSize");
    const removeFile = document.getElementById("removeFile");

    const encryptTab = document.getElementById("encryptTab");
    const decryptTab = document.getElementById("decryptTab");
    const operationMode = document.getElementById("operationMode");

    const securityForm = document.getElementById("securityForm");
    const passwordInput = document.getElementById("passwordInput");
    const togglePassword = document.getElementById("togglePassword");

    const processButton = document.getElementById("processButton");
    const processText = document.getElementById("processText");
    const processIcon = document.getElementById("processIcon");

    const processingArea = document.getElementById("processingArea");
    const resultBox = document.getElementById("resultBox");
    const resultTitle = document.getElementById("resultTitle");
    const resultMessage = document.getElementById("resultMessage");
    const downloadButton = document.getElementById("downloadButton");

    const errorBox = document.getElementById("errorBox");
    const errorMessage = document.getElementById("errorMessage");

    const recentActivity = document.getElementById("recentActivity");

    let currentFile = null;
    let isProcessing = false;


    // ======================================
    // SAFE HTML ESCAPING
    // ======================================

    function escapeHTML(value) {

        return String(value ?? "").replace(/[&<>"']/g, character => ({
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#039;"
        })[character]);

    }


    // ======================================
    // FILE SIZE FORMAT
    // ======================================

    function formatFileSize(bytes) {

        if (bytes < 1024) {
            return bytes + " Bytes";
        }

        if (bytes < 1024 * 1024) {
            return (bytes / 1024).toFixed(2) + " KB";
        }

        return (bytes / (1024 * 1024)).toFixed(2) + " MB";

    }


    // ======================================
    // DATE FORMAT
    // ======================================

    function formatDate(dateValue) {

        if (!dateValue) {
            return "Unknown";
        }

        const date = new Date(dateValue);

        if (Number.isNaN(date.getTime())) {
            return "Unknown";
        }

        return date.toLocaleString();

    }


    // ======================================
    // FILE SELECTION
    // ======================================

    function selectFile(file) {

        if (!file) {
            return;
        }

        hideMessages();

        const maxSize = 50 * 1024 * 1024;

        if (file.size > maxSize) {

            showError("File exceeds the 50 MB size limit.");

            return;
        }

        if (file.size === 0) {

            showError("Empty files are not supported.");

            return;
        }

        currentFile = file;

        fileName.textContent = file.name;
        fileSize.textContent = formatFileSize(file.size);

        uploadContent.classList.add("d-none");
        selectedFile.classList.remove("d-none");

    }


    // ======================================
    // REMOVE SELECTED FILE
    // ======================================

    function clearFile() {

        currentFile = null;

        fileInput.value = "";

        uploadContent.classList.remove("d-none");
        selectedFile.classList.add("d-none");

    }


    // ======================================
    // UPLOAD ZONE CLICK
    // ======================================

    if (uploadZone && fileInput) {

        uploadZone.addEventListener("click", event => {

            if (event.target.closest("#removeFile")) {
                return;
            }

            fileInput.click();

        });

        fileInput.addEventListener("change", () => {

            if (fileInput.files.length > 0) {
                selectFile(fileInput.files[0]);
            }

        });

    }


    // ======================================
    // REMOVE BUTTON
    // ======================================

    if (removeFile) {

        removeFile.addEventListener("click", event => {

            event.stopPropagation();

            clearFile();

        });

    }


    // ======================================
    // DRAG AND DROP
    // ======================================

    if (uploadZone) {

        ["dragenter", "dragover"].forEach(eventName => {

            uploadZone.addEventListener(eventName, event => {

                event.preventDefault();

                uploadZone.classList.add("drag-over");

            });

        });

        ["dragleave", "drop"].forEach(eventName => {

            uploadZone.addEventListener(eventName, event => {

                event.preventDefault();

                uploadZone.classList.remove("drag-over");

            });

        });

        uploadZone.addEventListener("drop", event => {

            const file = event.dataTransfer.files[0];

            if (file) {
                selectFile(file);
            }

        });

    }


    // ======================================
    // OPERATION MODE SWITCH
    // ======================================

    function setMode(mode) {

        if (isProcessing) {
            return;
        }

        operationMode.value = mode;

        encryptTab?.classList.toggle(
            "active",
            mode === "encrypt"
        );

        decryptTab?.classList.toggle(
            "active",
            mode === "decrypt"
        );

        if (mode === "encrypt") {

            processText.textContent = "Encrypt my file";
            processIcon.className = "bi bi-lock-fill";

        } else {

            processText.textContent = "Decrypt my file";
            processIcon.className = "bi bi-unlock-fill";

        }

        clearFile();
        hideMessages();

    }


    encryptTab?.addEventListener("click", () => {
        setMode("encrypt");
    });


    decryptTab?.addEventListener("click", () => {
        setMode("decrypt");
    });


    // ======================================
    // PASSWORD VISIBILITY
    // ======================================

    if (togglePassword) {

        togglePassword.addEventListener("click", () => {

            const isPassword = passwordInput.type === "password";

            passwordInput.type = isPassword ? "text" : "password";

            togglePassword.innerHTML = isPassword
                ? '<i class="bi bi-eye-slash"></i>'
                : '<i class="bi bi-eye"></i>';

            togglePassword.setAttribute(
                "aria-label",
                isPassword ? "Hide password" : "Show password"
            );

        });

    }


    // ======================================
    // SHOW ERROR
    // ======================================

    function showError(message) {

        if (!errorBox) {
            return;
        }

        errorMessage.textContent = message;

        errorBox.classList.remove("d-none");

    }


    // ======================================
    // HIDE MESSAGES
    // ======================================

    function hideMessages() {

        resultBox?.classList.add("d-none");

        errorBox?.classList.add("d-none");

        processingArea?.classList.add("d-none");

    }


    // ======================================
    // PROCESSING STATE
    // ======================================

    function setProcessing(state) {

        isProcessing = state;

        processButton.disabled = state;

        if (state) {

            processingArea.classList.remove("d-none");

            processText.textContent = "Processing...";

            processIcon.className = "bi bi-arrow-repeat";

            document.getElementById(
                "processingText"
            ).textContent = "Securing your file...";

            document.getElementById(
                "processingPercent"
            ).textContent = "Working";

        } else {

            processingArea.classList.add("d-none");

            const mode = operationMode.value;

            processText.textContent =
                mode === "encrypt"
                    ? "Encrypt my file"
                    : "Decrypt my file";

            processIcon.className =
                mode === "encrypt"
                    ? "bi bi-lock-fill"
                    : "bi bi-unlock-fill";

        }

    }


    // ======================================
    // FILE ENCRYPTION / DECRYPTION
    // ======================================

    if (securityForm) {

        securityForm.addEventListener("submit", async event => {

            event.preventDefault();

            if (isProcessing) {
                return;
            }

            hideMessages();

            if (!currentFile) {

                showError("Please select a file first.");

                return;
            }

            const password = passwordInput.value;

            if (!password || !password.trim()) {

                showError("Please enter your password.");

                passwordInput.focus();

                return;
            }

            const mode = operationMode.value;

            const endpoint =
                mode === "encrypt"
                    ? "/api/encrypt"
                    : "/api/decrypt";

            const formData = new FormData();

            formData.append("file", currentFile);

            formData.append("password", password);

            setProcessing(true);

            try {

                const response = await fetch(endpoint, {
                    method: "POST",
                    body: formData
                });

                const data = await response.json();

                if (!response.ok) {

                    throw new Error(
                        data.message ||
                        data.error ||
                        "File processing failed."
                    );

                }

                resultTitle.textContent =
                    mode === "encrypt"
                        ? "File encrypted successfully!"
                        : "File decrypted successfully!";

                resultMessage.textContent =
                    data.message + " Output: " + data.filename;

                downloadButton.href = data.download_url;

                downloadButton.setAttribute(
                    "download",
                    data.filename
                );

                resultBox.classList.remove("d-none");

                passwordInput.value = "";

                clearFile();

                await loadRecentActivity();

                await loadDashboardStats();

            } catch (error) {

                showError(
                    error.message ||
                    "Something went wrong. Please try again."
                );

            } finally {

                setProcessing(false);

            }

        });

    }


    // ======================================
    // LOAD RECENT ACTIVITY
    // ======================================

    async function loadRecentActivity() {

        if (!recentActivity) {
            return;
        }

        try {

            const response = await fetch("/api/history");

            if (!response.ok) {
                throw new Error("Unable to load history.");
            }

            const data = await response.json();

            const records = data.history || [];

            if (records.length === 0) {

                recentActivity.innerHTML = `
                    <tr>
                        <td colspan="4" class="empty-state">
                            No operations recorded yet.
                        </td>
                    </tr>
                `;

                return;
            }

            recentActivity.innerHTML = records.slice(0, 5).map(item => {

                const isEncrypt = item.operation === "Encryption";

                return `
                    <tr>

                        <td>
                            <div class="file-cell">
                                <i class="bi bi-file-earmark"></i>
                                <span>${escapeHTML(item.original_filename)}</span>
                            </div>
                        </td>

                        <td>
                            <span class="operation-pill ${isEncrypt ? "encrypt" : "decrypt"}">
                                ${escapeHTML(item.operation)}
                            </span>
                        </td>

                        <td>${escapeHTML(formatDate(item.created_at))}</td>

                        <td>
                            <span class="status-pill ${item.status === "Success" ? "success" : "failed"}">
                                ${escapeHTML(item.status)}
                            </span>
                        </td>

                    </tr>
                `;

            }).join("");

        } catch (error) {

            recentActivity.innerHTML = `
                <tr>
                    <td colspan="4" class="empty-state">
                        Unable to load activity.
                    </td>
                </tr>
            `;

            console.error(error);

        }

    }


    // ======================================
    // DASHBOARD STATISTICS
    // ======================================

    async function loadDashboardStats() {

        const totalElement = document.getElementById("totalOperations");

        const successElement = document.getElementById(
            "successfulOperations"
        );

        if (!totalElement || !successElement) {
            return;
        }

        try {

            const response = await fetch("/api/history");

            const data = await response.json();

            const records = data.history || [];

            totalElement.textContent = data.total ?? records.length;

            successElement.textContent = records.filter(
                item => item.status === "Success"
            ).length;

        } catch (error) {

            console.error("Unable to load dashboard statistics:", error);

        }

    }


    // ======================================
    // HISTORY PAGE
    // ======================================

    async function loadHistoryPage() {

        const tableBody = document.getElementById("historyTableBody");

        if (!tableBody) {
            return;
        }

        try {

            const response = await fetch("/api/history");

            if (!response.ok) {
                throw new Error("Unable to retrieve activity.");
            }

            const data = await response.json();

            const records = data.history || [];

            const successful = records.filter(
                item => item.status === "Success"
            ).length;

            const failed = records.filter(
                item => item.status === "Failed"
            ).length;

            document.getElementById("historyTotal").textContent =
                data.total ?? records.length;

            document.getElementById("historySuccess").textContent =
                successful;

            document.getElementById("historyFailed").textContent =
                failed;

            document.getElementById("historyCount").textContent =
                `Showing ${records.length} records`;

            if (records.length === 0) {

                tableBody.innerHTML = `
                    <tr>
                        <td colspan="5" class="empty-state">
                            No activity records found.
                        </td>
                    </tr>
                `;

                return;
            }

            tableBody.innerHTML = records.map(item => {

                const isEncrypt = item.operation === "Encryption";

                return `
                    <tr>

                        <td>
                            <div class="file-cell">
                                <i class="bi bi-file-earmark"></i>
                                <span>${escapeHTML(item.original_filename)}</span>
                            </div>
                        </td>

                        <td>
                            <span class="operation-pill ${isEncrypt ? "encrypt" : "decrypt"}">
                                ${escapeHTML(item.operation)}
                            </span>
                        </td>

                        <td>${escapeHTML(formatFileSize(item.file_size))}</td>

                        <td>${escapeHTML(formatDate(item.created_at))}</td>

                        <td>
                            <span class="status-pill ${item.status === "Success" ? "success" : "failed"}">
                                ${escapeHTML(item.status)}
                            </span>
                        </td>

                    </tr>
                `;

            }).join("");

        } catch (error) {

            tableBody.innerHTML = `
                <tr>
                    <td colspan="5" class="empty-state">
                        Unable to load activity records.
                    </td>
                </tr>
            `;

            console.error(error);

        }

    }


    // ======================================
    // REFRESH HISTORY
    // ======================================

    document.getElementById("refreshHistory")?.addEventListener(
        "click",
        loadHistoryPage
    );


    // ======================================
    // MOBILE SIDEBAR
    // ======================================

    const menuToggle = document.getElementById("menuToggle");

    const sidebar = document.getElementById("sidebar");

    menuToggle?.addEventListener("click", () => {

        sidebar.classList.toggle("open");

    });


    // ======================================
    // INITIAL PAGE LOAD
    // ======================================

    loadRecentActivity();

    loadDashboardStats();

    loadHistoryPage();

});
