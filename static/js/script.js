/**
 * Simple frontend validation for the registration form.
 * This provides immediate feedback to the user before submitting to the server.
 */
document.addEventListener('DOMContentLoaded', () => {
    const regForm = document.getElementById('registration-form');

    if (regForm) {
        regForm.addEventListener('submit', (e) => {
            let isValid = true; // Assume form is valid initially

            // Clear all previous error messages
            document.querySelectorAll('.error-message').forEach(span => {
                span.textContent = '';
                span.style.display = 'none';
            });

            // 1. Validate Name
            const name = document.getElementById('name');
            const nameError = document.getElementById('name-error');
            if (name.value.trim() === '') {
                isValid = false;
                nameError.textContent = 'Full Name is required.';
                nameError.style.display = 'block';
            }

            // 2. Validate Email
            const email = document.getElementById('email');
            const emailError = document.getElementById('email-error');
            const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
            if (email.value.trim() === '') {
                isValid = false;
                emailError.textContent = 'Email is required.';
                emailError.style.display = 'block';
            } else if (!emailPattern.test(email.value)) {
                isValid = false;
                emailError.textContent = 'Please enter a valid email address.';
                emailError.style.display = 'block';
            }

            // 3. Validate Password
            const password = document.getElementById('password');
            const passwordError = document.getElementById('password-error');
            if (password.value.length < 8) {
                isValid = false;
                passwordError.textContent = 'Password must be at least 8 characters long.';
                passwordError.style.display = 'block';
            }

            // 4. Validate Photo Upload
            const photo = document.getElementById('photo');
            const photoError = document.getElementById('photo-error');
            if (photo.files.length === 0) {
                isValid = false;
                photoError.textContent = 'Photo upload is required.';
                photoError.style.display = 'block';
            }

            // 5. Validate ID Proof Upload
            const idProof = document.getElementById('id_proof');
            const idProofError = document.getElementById('id-proof-error');
            if (idProof.files.length === 0) {
                isValid = false;
                idProofError.textContent = 'ID Proof upload is required.';
                idProofError.style.display = 'block';
            }

            // If any validation failed, prevent the form from submitting
            if (!isValid) {
                e.preventDefault();
                // Find the first error message and scroll to it
                const firstError = document.querySelector('.error-message[style*="block"]');
                if (firstError) {
                    firstError.scrollIntoView({ behavior: 'smooth', block: 'center' });
                }
                alert('Please correct the errors on the form.'); // Simple alert
            }
        });
    }
});