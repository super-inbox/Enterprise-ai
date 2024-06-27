
const emailForm = document.getElementById('emailForm');
const emailInput = document.getElementById('emailData');
const message = document.getElementById('emailMessage');

emailForm.addEventListener('submit', function(event) {
  event.preventDefault(); // Prevent default form submission

  const email = emailInput.value;

  // Regular expression for email validation
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

  if (emailRegex.test(email)) {
    message.textContent = "Valid email address.";
    generateQRCode();
  } else {
    message.textContent = "Invalid email address. Please enter a valid email.";
  }
});
