const customerNameInput = document.getElementById("customer-name");
const budgetInput = document.getElementById("budget");
const campaignModeSelect = document.getElementById("campaign-mode");
const recommendationStrategySelect = document.getElementById("recommendation-strategy");
const recommendButton = document.getElementById("recommend-button");
const mediaCheckboxes = document.querySelectorAll(".media-checkbox");
const mediaSearchInput = document.getElementById("media-search");
const filterChips = Array.from(document.querySelectorAll(".filter-chip"));
const mediaGroups = Array.from(document.querySelectorAll(".media-group"));
const catalogCount = document.getElementById("catalog-count");
const tabTriggers = Array.from(document.querySelectorAll("[data-tab-target]"));
const tabPanels = Array.from(document.querySelectorAll(".tab-panel"));
const budgetWarning = document.getElementById("budget-warning");
const summaryName = document.getElementById("summary-name");
const selectedMediaList = document.getElementById("selected-media-list");
const totalPriceElement = document.getElementById("total-price");
const whatsappButton = document.getElementById("whatsapp-button");
const totalRow = document.querySelector(".total-row");
const recommendationList = document.getElementById("recommendation-list");
const recommendationNote = document.getElementById("recommendation-note");
const recommendationBadge = document.getElementById("recommendation-badge");
const mediaItems = window.MEDIA_ITEMS || [];
const whatsappNumber = window.APP_CONFIG?.whatsappNumber || "";
let activeCatalogFilter = "all";

const PRICE_UNIT = 50000;
const MODE_LABELS = {
    branding: "Branding",
    viral: "Viral",
    seo: "SEO",
};
const STRATEGY_LABELS = {
    smart: "Smart Mix",
    mode: "Mode Focus",
};
const MODE_PRIORITY_MAPS = {
    branding: {
        "Tier 1": 120,
        "Tier 2": 88,
        "Tier 3": 70,
        "Tier 4": 50,
        "Social A": 42,
        "Social B": 30,
    },
    viral: {
        "Tier 1": 35,
        "Tier 2": 48,
        "Tier 3": 70,
        "Tier 4": 72,
        "Social A": 120,
        "Social B": 100,
    },
    seo: {
        "Tier 1": 50,
        "Tier 2": 75,
        "Tier 3": 120,
        "Tier 4": 100,
        "Social A": 40,
        "Social B": 28,
    },
};
const SMART_FILLER_PRIORITY_MAPS = {
    branding: {
        "Tier 2": 118,
        "Tier 3": 112,
        "Tier 4": 72,
        "Social A": 36,
        "Social B": 24,
    },
    viral: {
        "Tier 2": 44,
        "Tier 3": 76,
        "Tier 4": 70,
        "Social A": 120,
        "Social B": 104,
    },
    seo: {
        "Tier 2": 78,
        "Tier 3": 120,
        "Tier 4": 102,
        "Social A": 32,
        "Social B": 24,
    },
};
const cheapestMediaPrice = mediaItems.reduce(
    (minPrice, item) => Math.min(minPrice, item.price),
    Number.POSITIVE_INFINITY
);

function formatRupiah(value) {
    return `IDR ${Number(value).toLocaleString("id-ID")}`;
}

function getSelectedMedia() {
    return Array.from(mediaCheckboxes)
        .filter((checkbox) => checkbox.checked)
        .map((checkbox) => ({
            id: Number(checkbox.value),
            name: checkbox.dataset.name,
            category: checkbox.dataset.category,
            price: Number(checkbox.dataset.price),
        }));
}

function setBudgetWarning(message = "") {
    budgetWarning.textContent = message;
    budgetWarning.classList.toggle("hidden", !message);
}

function activateTab(tabId) {
    tabPanels.forEach((panel) => {
        const isActive = panel.id === tabId;
        panel.hidden = !isActive;
        panel.classList.toggle("active", isActive);
    });

    tabTriggers.forEach((trigger) => {
        const isActive = trigger.dataset.tabTarget === tabId;
        trigger.classList.toggle("active", isActive);
        if (trigger.getAttribute("role") === "tab") {
            trigger.setAttribute("aria-selected", String(isActive));
        }
    });
}

function clearSelections() {
    mediaCheckboxes.forEach((checkbox) => {
        checkbox.checked = false;
    });
}

function updateCatalogCount(visibleCount) {
    catalogCount.textContent = `${visibleCount} Item`;
}

function setActiveCatalogFilter(filterValue) {
    activeCatalogFilter = filterValue;
    filterChips.forEach((chip) => {
        chip.classList.toggle("active", chip.dataset.filter === filterValue);
    });
}

function filterMediaCatalog() {
    const keyword = (mediaSearchInput?.value || "").trim().toLowerCase();
    let visibleCount = 0;

    mediaGroups.forEach((group) => {
        const matchesGroupFilter =
            activeCatalogFilter === "all" || group.dataset.category === activeCatalogFilter;
        const mediaCards = Array.from(group.querySelectorAll(".media-item"));
        let groupVisibleItems = 0;

        mediaCards.forEach((card) => {
            const matchesKeyword =
                !keyword ||
                card.dataset.mediaName.includes(keyword) ||
                card.dataset.mediaCategory.toLowerCase().includes(keyword);
            const isVisible = matchesGroupFilter && matchesKeyword;
            card.hidden = !isVisible;

            if (isVisible) {
                groupVisibleItems += 1;
                visibleCount += 1;
            }
        });

        group.hidden = groupVisibleItems === 0;
        if (groupVisibleItems > 0 && (keyword || activeCatalogFilter !== "all")) {
            group.open = true;
        }
    });

    updateCatalogCount(visibleCount);
}

function resetCatalogView() {
    if (mediaSearchInput) {
        mediaSearchInput.value = "";
    }

    setActiveCatalogFilter("all");
    filterMediaCatalog();
}

function markRecommendationPending() {
    if (recommendationBadge.textContent === "Belum ada") {
        return;
    }

    recommendationBadge.textContent = "Perlu update";
    recommendationNote.textContent = "Pilihan budget atau mode campaign berubah. Klik lagi tombol Susun Paket Otomatis untuk memperbarui rekomendasi media.";
}

function renderRecommendations(result, budget) {
    if (!result || result.selectedItems.length === 0) {
        recommendationBadge.textContent = "Belum ada";
        recommendationNote.textContent = "Masukkan budget, pilih strategi campaign, lalu biarkan sistem membantu menyusun kombinasi media yang paling sesuai.";
        recommendationList.innerHTML = '<li class="empty-state">Belum ada rekomendasi paket.</li>';
        return;
    }

    recommendationBadge.textContent = `${result.selectedItems.length} media`;
    recommendationNote.textContent =
        `${result.note} ` +
        `${STRATEGY_LABELS[result.strategy]} | ${MODE_LABELS[result.mode]} | ` +
        `${formatRupiah(result.total)} dari budget ${formatRupiah(budget)}` +
        (result.leftover > 0 ? ` | sisa ${formatRupiah(result.leftover)}` : " | budget terpakai optimal");

    recommendationList.innerHTML = result.selectedItems
        .map(
            (item) => `
                <li class="recommendation-item">
                    <div>
                        <span class="recommendation-item-title">${item.name}</span>
                        <span class="recommendation-item-meta">${item.category}</span>
                    </div>
                    <span class="recommendation-item-price">${formatRupiah(item.price)}</span>
                </li>
            `
        )
        .join("");
}

function renderSummary() {
    const selectedMedia = getSelectedMedia();
    const customerName = customerNameInput.value.trim();
    const budget = Number(budgetInput.value) || 0;
    const total = selectedMedia.reduce((sum, item) => sum + item.price, 0);
    const isBudgetExceeded = budget > 0 && total > budget;

    summaryName.textContent = customerName || "-";
    totalPriceElement.textContent = formatRupiah(total);
    totalRow.classList.toggle("exceeded", isBudgetExceeded);
    whatsappButton.disabled = selectedMedia.length === 0 || !whatsappNumber;

    if (isBudgetExceeded) {
        setBudgetWarning("Total pilihan saat ini sudah melewati budget campaign yang Anda tentukan.");
    } else if (budgetWarning.textContent === "Total pilihan saat ini sudah melewati budget campaign yang Anda tentukan.") {
        setBudgetWarning("");
    }

    if (selectedMedia.length === 0) {
        selectedMediaList.innerHTML = '<li class="empty-state">Belum ada media yang dipilih.</li>';
        return;
    }

    selectedMediaList.innerHTML = selectedMedia
        .map(
            (item) => `
                <li class="selected-media-row">
                    <div>
                        <strong>${item.name}</strong>
                        <span>${item.category}</span>
                    </div>
                    <span>${formatRupiah(item.price)}</span>
                </li>
            `
        )
        .join("");
}

function isBetterState(candidate, current) {
    if (!candidate) {
        return false;
    }

    if (!current) {
        return true;
    }

    if (candidate.score !== current.score) {
        return candidate.score > current.score;
    }

    if (candidate.spent !== current.spent) {
        return candidate.spent > current.spent;
    }

    return candidate.count > current.count;
}

function buildBestPackage(items, budget, priorityMap) {
    const budgetUnits = Math.floor(budget / PRICE_UNIT);
    const dp = Array.from({ length: budgetUnits + 1 }, () => null);
    dp[0] = { score: 0, spent: 0, count: 0, items: [] };

    items.forEach((item) => {
        const itemUnits = Math.round(item.price / PRICE_UNIT);
        const itemPriority = priorityMap[item.category] || 1;
        const itemScore = itemPriority * itemUnits;

        for (let cap = budgetUnits; cap >= itemUnits; cap -= 1) {
            const previous = dp[cap - itemUnits];
            if (!previous) {
                continue;
            }

            const candidate = {
                score: previous.score + itemScore,
                spent: previous.spent + item.price,
                count: previous.count + 1,
                items: [...previous.items, item],
            };

            if (isBetterState(candidate, dp[cap])) {
                dp[cap] = candidate;
            }
        }
    });

    return dp.reduce((best, state) => (isBetterState(state, best) ? state : best), null);
}

function buildRecommendation(mode, strategy, budget) {
    if (budget < cheapestMediaPrice) {
        return {
            error: `Budget minimal untuk mulai menyusun rekomendasi adalah ${formatRupiah(cheapestMediaPrice)}.`,
        };
    }

    const tierOneItems = mediaItems.filter((item) => item.category === "Tier 1");
    let selectedItems = [];
    let planningNote = "";

    if (strategy === "smart" && budget >= (tierOneItems[0]?.price || Number.MAX_SAFE_INTEGER)) {
        const seedItem = tierOneItems[0];
        const remainingBudget = budget - seedItem.price;
        const fillerPool = mediaItems.filter(
            (item) => item.id !== seedItem.id && item.category !== "Tier 1"
        );
        const fillerPackage = buildBestPackage(
            fillerPool,
            remainingBudget,
            SMART_FILLER_PRIORITY_MAPS[mode]
        );

        selectedItems = [seedItem, ...(fillerPackage?.items || [])];
        planningNote = "Smart Mix aktif: satu media utama digunakan sebagai anchor utama, lalu sisanya disesuaikan dengan tujuan campaign.";
    } else {
        const bestPackage = buildBestPackage(mediaItems, budget, MODE_PRIORITY_MAPS[mode]);
        selectedItems = bestPackage?.items || [];
        planningNote =
            strategy === "smart"
                ? "Budget belum cukup untuk paket dengan media utama Tier 1, jadi sistem mengalihkan rekomendasi ke kombinasi paling relevan sesuai tujuan campaign."
                : "Mode Focus aktif: paket disusun penuh mengikuti fokus campaign yang Anda pilih.";
    }

    const total = selectedItems.reduce((sum, item) => sum + item.price, 0);

    if (selectedItems.length === 0) {
        return {
            error: "Belum ada kombinasi media yang cocok dengan budget ini. Silakan tingkatkan budget atau pilih strategi lain.",
        };
    }

    return {
        mode,
        strategy,
        note: planningNote,
        selectedItems,
        total,
        leftover: Math.max(0, budget - total),
    };
}

function applyRecommendation(result, budget) {
    resetCatalogView();
    clearSelections();

    const selectedIds = new Set(result.selectedItems.map((item) => item.id));
    mediaCheckboxes.forEach((checkbox) => {
        checkbox.checked = selectedIds.has(Number(checkbox.value));
    });

    setBudgetWarning("");
    renderRecommendations(result, budget);
    renderSummary();
}

function handleRecommendation() {
    const budget = Number(budgetInput.value) || 0;
    const mode = campaignModeSelect.value;
    const strategy = recommendationStrategySelect.value;

    if (!budget) {
        setBudgetWarning("Masukkan budget campaign terlebih dahulu agar sistem bisa menyusun rekomendasi.");
        renderRecommendations(null, 0);
        return;
    }

    const result = buildRecommendation(mode, strategy, budget);

    if (result.error) {
        setBudgetWarning(result.error);
        renderRecommendations(null, budget);
        return;
    }

    applyRecommendation(result, budget);
}

function sendToWhatsApp() {
    const selectedMedia = getSelectedMedia();
    const customerName = customerNameInput.value.trim() || "-";
    const budget = Number(budgetInput.value) || 0;
    const total = selectedMedia.reduce((sum, item) => sum + item.price, 0);
    const selectedMode = MODE_LABELS[campaignModeSelect.value];
    const selectedStrategy = STRATEGY_LABELS[recommendationStrategySelect.value];

    if (selectedMedia.length === 0 || !whatsappNumber) {
        return;
    }

    const mediaLines = selectedMedia
        .map((item) => `- ${item.name} (${item.category}) - ${formatRupiah(item.price)}`)
        .join("\n");

    const message =
        "Halo INFOVERSE.ID, saya ingin order campaign:\n" +
        `Nama: ${customerName}\n` +
        `Budget: ${budget ? formatRupiah(budget) : "-"}\n` +
        `Strategi: ${selectedStrategy}\n` +
        `Mode Campaign: ${selectedMode}\n` +
        "Media:\n" +
        `${mediaLines}\n` +
        `Total: ${formatRupiah(total)}\n` +
        "Mohon info langkah selanjutnya.";

    const whatsappUrl = `https://wa.me/${whatsappNumber}?text=${encodeURIComponent(message)}`;
    window.open(whatsappUrl, "_blank");
}

mediaCheckboxes.forEach((checkbox) => {
    checkbox.addEventListener("change", renderSummary);
});

tabTriggers.forEach((trigger) => {
    trigger.addEventListener("click", () => {
        activateTab(trigger.dataset.tabTarget);
    });
});

customerNameInput.addEventListener("input", renderSummary);
mediaSearchInput.addEventListener("input", filterMediaCatalog);
filterChips.forEach((chip) => {
    chip.addEventListener("click", () => {
        setActiveCatalogFilter(chip.dataset.filter);
        filterMediaCatalog();
    });
});
budgetInput.addEventListener("input", () => {
    setBudgetWarning("");
    markRecommendationPending();
    renderSummary();
});
campaignModeSelect.addEventListener("change", () => {
    setBudgetWarning("");
    markRecommendationPending();
});
recommendationStrategySelect.addEventListener("change", () => {
    setBudgetWarning("");
    markRecommendationPending();
});
recommendButton.addEventListener("click", handleRecommendation);
whatsappButton.addEventListener("click", sendToWhatsApp);

activateTab("portfolio-tab");
renderSummary();
renderRecommendations(null, 0);
filterMediaCatalog();
