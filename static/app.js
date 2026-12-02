function confirmDelete(name) {
    return confirm(`Delete "${name}"?\n\nThis action cannot be undone.`);
}

const searchInput = document.getElementById("searchInput");
if (searchInput) {
    let timer;
    searchInput.addEventListener("input", () => {
        clearTimeout(timer);
        timer = setTimeout(() => {
            const params = new URLSearchParams(window.location.search);
            const value = searchInput.value.trim();
            if (value) params.set("q", value);
            else params.delete("q");
            window.location.search = params.toString();
        }, 450);
    });
}

document.querySelectorAll(".flash").forEach((el) => {
    setTimeout(() => {
        el.style.transition = "opacity .4s, transform .4s";
        el.style.opacity = "0";
        el.style.transform = "translateY(-8px)";
        setTimeout(() => el.remove(), 450);
    }, 3500);
});
