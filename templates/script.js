document.addEventListener("DOMContentLoaded", function () {
  const modal = document.getElementById("netmonkModal");
  const modalContent = document.getElementById("netmonkModalContent");
  const openBtn = document.getElementById("openNetmonkModal");
  const closeBtn = document.getElementById("closeNetmonkModal");

  openBtn.addEventListener("click", () => {
    modal.classList.remove("hidden");
    modal.classList.add("flex");

    setTimeout(() => {
      modalContent.classList.remove("opacity-0", "scale-95");
      modalContent.classList.add("opacity-100", "scale-100");
    }, 10);

    let startPicker = flatpickr("#start_date", {
      dateFormat: "Y-m-d",
      onChange: function (selectedDates, dateStr, instance) {
        endPicker.set("minDate", dateStr);
      },
    });
    let endPicker = flatpickr("#end_date", {
      dateFormat: "Y-m-d",
    });
  });

  function closeModal() {
    modalContent.classList.remove("opacity-100", "scale-100");
    modalContent.classList.add("opacity-0", "scale-95");

    setTimeout(() => {
      modal.classList.remove("flex");
      modal.classList.add("hidden");
    }, 300);
  }

  closeBtn.addEventListener("click", closeModal);
  modal.addEventListener("click", (e) => {
    if (e.target === modal) {
      closeModal();
    }
  });
});

document.addEventListener("DOMContentLoaded", function () {
  const netmonkForm = document.getElementById("netmonkForm");
  netmonkForm.addEventListener("submit", function (e) {
    e.preventDefault();

    const startDate = document.getElementById("start_date").value;
    const endDate = document.getElementById("end_date").value;

    if (new Date(endDate) < new Date(startDate)) {
      Swal.fire({
        icon: "error",
        title: "Invalid Date",
        text: "End Date cannot be earlier than Start Date",
      });
      return;
    }

    document.getElementById("start_date_netmonk_wrapper").style.display =
      "none";
    document.getElementById("end_date_netmonk_wrapper").style.display = "none";
    document.getElementById("auth_netmonk_wrapper").style.display = "none";
    document.getElementById("profile_netmonk_wrapper").style.display = "none";

    Swal.fire({
      title: "Processing...",
      text: "Please wait while we scrape the data",
      showConfirmButton: false,
      willOpen: () => {
        Swal.showLoading();
      },
    });

    const formData = new FormData(netmonkForm);
    fetch("/netmonk-scrape", {
      method: "POST",
      body: formData,
    })
      .then((response) => {
        if (!response.ok) throw new Error("Scraping failed");
        return response.blob();
      })
      .then((blob) => {
        Swal.fire(
          "Success!",
          "Data scraped successfully! Downloading file...",
          "success"
        );

        const url = window.URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        const startDateValue = document.getElementById("start_date").value;
        const endDateValue = document.getElementById("end_date").value;
        const fileName = `netmonk_${startDateValue}_to_${endDateValue}.xlsx`;
        a.download = fileName;

        document.body.appendChild(a);
        a.click();
        a.remove();
      })
      .catch((err) => {
        Swal.fire("Error!", "An error occurred during scraping", "error");
      })
      .finally(() => {
        setTimeout(() => {
          document.getElementById("start_date_netmonk_wrapper").style.display =
            "block";
          document.getElementById("end_date_netmonk_wrapper").style.display =
            "block";
          document.getElementById("auth_netmonk_wrapper").style.display =
            "block";
          document.getElementById("profile_netmonk_wrapper").style.display =
            "block";
        }, 2000);
      });
  });
});

document.addEventListener("DOMContentLoaded", function () {
  const ssModal = document.getElementById("netmonkSSModal");
  const ssModalContent = document.getElementById("netmonkSSModalContent");
  const openSSBtn = document.getElementById("openNetmonkSSModal");
  const closeSSBtn = document.getElementById("closeNetmonkSSModal");

  openSSBtn.addEventListener("click", () => {
    ssModal.classList.remove("hidden");
    ssModal.classList.add("flex");
    setTimeout(() => {
      ssModalContent.classList.remove("opacity-0", "scale-95");
      ssModalContent.classList.add("opacity-100", "scale-100");
    }, 10);

    let startPicker = flatpickr("#ss_start_date", {
      dateFormat: "Y-m-d",
      onChange: function (selectedDates, dateStr, instance) {
        endPicker.set("minDate", dateStr);
      },
    });
    let endPicker = flatpickr("#ss_end_date", {
      dateFormat: "Y-m-d",
    });
  });

  function closeSSModal() {
    ssModalContent.classList.remove("opacity-100", "scale-100");
    ssModalContent.classList.add("opacity-0", "scale-95");
    setTimeout(() => {
      ssModal.classList.remove("flex");
      ssModal.classList.add("hidden");
    }, 300);
  }

  closeSSBtn.addEventListener("click", closeSSModal);
  ssModal.addEventListener("click", (e) => {
    if (e.target === ssModal) {
      closeSSModal();
    }
  });
});

document.addEventListener("DOMContentLoaded", function () {
  const netmonkSSForm = document.getElementById("netmonkSSForm");
  netmonkSSForm.addEventListener("submit", function (e) {
    e.preventDefault();
    document.getElementById("start_date_wrapper").style.display = "none";
    document.getElementById("end_date_wrapper").style.display = "none";
    document.getElementById("auth_wrapper").style.display = "none";
    document.getElementById("profile_wrapper").style.display = "none";

    Swal.fire({
      title: "Processing...",
      text: "Please wait while we capture screenshots",
      showConfirmButton: false,
      willOpen: () => {
        Swal.showLoading();
      },
    });

    const formData = new FormData(netmonkSSForm);
    fetch("/netmonk-ss", {
      method: "POST",
      body: formData,
    })
      .then((response) => {
        if (!response.ok)
          throw new Error(
            "Failed to capture screenshots, please check your input/connection"
          );
        return response.blob();
      })
      .then((blob) => {
        Swal.fire(
          "Success!",
          "Screenshots captured successfully! Downloading file...",
          "success"
        );

        const url = window.URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        const startDateValue = document.getElementById("ss_start_date").value;
        const endDateValue = document.getElementById("ss_end_date").value;
        const fileName = `netmonk_${startDateValue}_to_${endDateValue}.zip`;
        a.download = fileName;
        document.body.appendChild(a);
        a.click();
        a.remove();

        setTimeout(function () {
          document.getElementById("start_date_wrapper").style.display = "block";
          document.getElementById("end_date_wrapper").style.display = "block";
          document.getElementById("auth_wrapper").style.display = "block";
          document.getElementById("profile_wrapper").style.display = "block";
        }, 2000);
      })
      .catch((err) => {
        Swal.fire(
          "Error!",
          "An error occurred while capturing screenshots",
          "error"
        );
        setTimeout(function () {
          document.getElementById("start_date_wrapper").style.display = "block";
          document.getElementById("end_date_wrapper").style.display = "block";
          document.getElementById("auth_wrapper").style.display = "block";
          document.getElementById("profile_wrapper").style.display = "block";
        }, 2000);
      });
  });
});

document.addEventListener("DOMContentLoaded", function () {
  const modal = document.getElementById("cactiModal");
  const modalContent = document.getElementById("cactiModalContent");
  const openBtn = document.getElementById("openCactiModal");
  const closeBtn = document.getElementById("closeCactiModal");

  openBtn.addEventListener("click", () => {
    modal.classList.remove("hidden");
    modal.classList.add("flex");

    setTimeout(() => {
      modalContent.classList.remove("opacity-0", "scale-95");
      modalContent.classList.add("opacity-100", "scale-100");
    }, 10);

    let startPicker = flatpickr("#cacti_start_date", {
      dateFormat: "Y-m-d",
      onChange: function (selectedDates, dateStr, instance) {
        endPicker.set("minDate", dateStr);
      },
    });
    let endPicker = flatpickr("#cacti_end_date", {
      dateFormat: "Y-m-d",
    });
  });

  function closeCactiModal() {
    modalContent.classList.remove("opacity-100", "scale-100");
    modalContent.classList.add("opacity-0", "scale-95");

    setTimeout(() => {
      modal.classList.remove("flex");
      modal.classList.add("hidden");
    }, 300);
  }

  closeBtn.addEventListener("click", closeCactiModal);
  modal.addEventListener("click", (e) => {
    if (e.target === modal) {
      closeCactiModal();
    }
  });
});

document.addEventListener("DOMContentLoaded", function () {
  const CactiForm = document.getElementById("cactiForm");
  CactiForm.addEventListener("submit", function (e) {
    e.preventDefault();
    document.getElementById("start_date_wrapper").style.display = "none";
    document.getElementById("end_date_wrapper").style.display = "none";

    Swal.fire({
      title: "Processing...",
      text: "Please wait while we scrape the data",
      showConfirmButton: false,
      willOpen: () => {
        Swal.showLoading();
      },
    });

    const formData = new FormData(CactiForm);
    fetch("/cacti", {
      method: "POST",
      body: formData,
    })
      .then((response) => {
        if (!response.ok)
          throw new Error(
            "Failed to fetch Netmonk data, please check your input/connection"
          );
        return response.blob();
      })
      .then((blob) => {
        Swal.fire(
          "Success!",
          "Cacti data scraped successfully! Downloading file...",
          "success"
        );

        const url = window.URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        const startDateValue =
          document.getElementById("cacti_start_date").value;
        const endDateValue = document.getElementById("cacti_end_date").value;
        const fileName = `cacti_${startDateValue}_to_${endDateValue}.xlsx`;
        a.download = fileName;
        document.body.appendChild(a);
        a.click();
        a.remove();

        setTimeout(function () {
          document.getElementById("start_date_cacti_wrapper").style.display =
            "block";
          document.getElementById("end_date_cacti_wrapper").style.display =
            "block";
        }, 2000);
      })
      .catch((err) => {
        Swal.fire(
          "Error!",
          "An error occurred while scraping Cacti data",
          "error"
        );
        setTimeout(function () {
          document.getElementById("start_date_cacti_wrapper").style.display =
            "block";
          document.getElementById("end_date_cacti_wrapper").style.display =
            "block";
        }, 2000);
      });
  });
});
