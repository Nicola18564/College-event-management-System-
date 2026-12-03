
document.addEventListener("DOMContentLoaded", function () {
    const form = document.getElementById("registrationForm");

    if (form) {
        form.addEventListener("submit", function (event) {
            const email = form.querySelector('input[name="email"]');

            if (!email.value.includes("@")) {
                event.preventDefault();
                alert("Please enter a valid email address.");
            }
        });
    }
});
