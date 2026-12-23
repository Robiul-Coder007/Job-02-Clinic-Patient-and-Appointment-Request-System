document.addEventListener('DOMContentLoaded', function () {
    const enquiryForm = document.getElementById('enquiryForm');
    if (enquiryForm) {
        enquiryForm.addEventListener('submit', function () {
            console.log('Green Life Clinic enquiry form submitted.');
        });
    }
});