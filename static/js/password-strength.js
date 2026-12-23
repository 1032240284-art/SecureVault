
document.addEventListener("DOMContentLoaded", () => {

    const passwordInput = document.getElementById("passwordInput");

    if (!passwordInput) return;

    // Create password strength interface
    const strengthContainer = document.createElement("div");

    strengthContainer.className = "password-strength";

    strengthContainer.innerHTML = `
        <div class="strength-header">
            <span>Password strength</span>
            <strong id="strengthLabel">Not entered</strong>
        </div>

        <div class="strength-bars">
            <span></span>
            <span></span>
            <span></span>
            <span></span>
        </div>

        <p id="strengthAdvice">
            Enter a password to check its strength.
        </p>
    `;

    const passwordWrapper = passwordInput.closest(".password-wrapper");

    passwordWrapper.insertAdjacentElement(
        "afterend",
        strengthContainer
    );

    const strengthLabel = document.getElementById("strengthLabel");
    const strengthAdvice = document.getElementById("strengthAdvice");

    const bars = strengthContainer.querySelectorAll(".strength-bars span");


    // Password strength evaluation
    function evaluatePassword(password) {

        if (!password) {
            return {
                score: 0,
                label: "Not entered",
                advice: "Enter a password to check its strength."
            };
        }

        let score = 0;

        if (password.length >= 8) score++;
        if (password.length >= 12) score++;
        if (password.length >= 16) score++;

        if (/[a-z]/.test(password) && /[A-Z]/.test(password)) {
            score++;
        }

        if (/[0-9]/.test(password)) {
            score++;
        }

        if (/[^A-Za-z0-9]/.test(password)) {
            score++;
        }

        if (score <= 2) {
            return {
                score: 1,
                label: "Weak",
                advice: "Use a longer password with more character variety."
            };
        }

        if (score <= 4) {
            return {
                score: 2,
                label: "Fair",
                advice: "Try adding more length and character variety."
            };
        }

        if (score <= 5) {
            return {
                score: 3,
                label: "Good",
                advice: "Good password. Consider making it longer."
            };
        }

        return {
            score: 4,
            label: "Strong",
            advice: "Good work! Keep this password private."
        };

    }


    // Update visual strength indicator
    function updateStrength() {

        const password = passwordInput.value;

        const result = evaluatePassword(password);

        strengthLabel.textContent = result.label;

        strengthAdvice.textContent = result.advice;

        bars.forEach((bar, index) => {

            bar.className = "";

            if (index < result.score) {
                bar.classList.add("filled", `level-${result.score}`);
            }

        });

    }


    passwordInput.addEventListener("input", updateStrength);

    passwordInput.addEventListener("change", updateStrength);

    // Reset the indicator when the password is cleared
    passwordInput.addEventListener("reset-strength", updateStrength);

    updateStrength();

});
