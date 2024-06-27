// Click Button Get Code
function generateQRCode() {
  var data = document.getElementById("emailData").value
  eel.send_email(data)
  // swal fire from sweetAlertPopUp
    Swal.fire({
        title: 'Notification',
        text: 'QR code generation successful.',
        icon: 'success',
        confirmButtonText: 'Cool'
      })
}
