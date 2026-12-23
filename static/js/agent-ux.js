/**
 * @fileoverview Ergonomie agent de terrain, validation en temps réel et accessibilité
 * pour la Régie des Parkings Publics de Bujumbura.
 */

document.addEventListener('DOMContentLoaded', function () {
    'use strict';

    initPlateInputs();
    initChangeCalculator();
    initMobileTableLabels();
    initPasswordToggles();
    initFormSubmitLoading();
});

/**
 * Formate en majuscules les champs de plaque d'immatriculation et affiche
 * un retour de validation en temps réel pour l'enregistrement d'entrée.
 */
function initPlateInputs() {
    const plateInputs = document.querySelectorAll(
        'input[name="plate_number"], input#id_plate_number, input[name="q"]'
    );

    plateInputs.forEach(function (input) {
        let feedbackEl = input.parentElement.querySelector('.live-plate-feedback');
        if (!feedbackEl && input.name === 'plate_number') {
            feedbackEl = document.createElement('div');
            feedbackEl.className = 'live-plate-feedback small mt-2 d-none';
            feedbackEl.setAttribute('aria-live', 'polite');
            input.parentElement.appendChild(feedbackEl);
        }

        input.addEventListener('input', function () {
            const start = this.selectionStart;
            const end = this.selectionEnd;
            const originalVal = this.value;
            const cleanedVal = originalVal.toUpperCase();

            if (originalVal !== cleanedVal) {
                this.value = cleanedVal;
                if (start !== null && end !== null) {
                    this.setSelectionRange(start, end);
                }
            }

            if (feedbackEl) {
                const val = this.value.trim();
                if (val.length === 0) {
                    feedbackEl.className = 'live-plate-feedback small mt-2 d-none';
                    input.classList.remove('is-valid', 'is-invalid');
                } else if (val.length < 3) {
                    feedbackEl.className = 'live-plate-feedback small mt-2 text-navy fw-semibold';
                    feedbackEl.innerHTML =
                        '<i class="fa-solid fa-triangle-exclamation me-1" aria-hidden="true"></i>' +
                        'Immatriculation trop courte (min. 3 caractères)';
                    input.classList.add('is-invalid');
                    input.classList.remove('is-valid');
                } else {
                    feedbackEl.className = 'live-plate-feedback small mt-2 text-navy fw-semibold';
                    feedbackEl.innerHTML =
                        '<i class="fa-solid fa-circle-check me-1" aria-hidden="true"></i>' +
                        'Format valide : <span class="plate-badge ms-1"></span>';
                    feedbackEl.querySelector('.plate-badge').textContent = val;
                    input.classList.remove('is-invalid');
                    input.classList.add('is-valid');
                }
            }
        });
    });
}

/**
 * Initialise le calculateur instantané de monnaie à rendre (en BIF) sur l'écran de sortie.
 */
function initChangeCalculator() {
    const amountDueElement = document.querySelector('[data-amount-due]');
    const amountPaidInput = document.querySelector('input[name="amount_paid"], #id_amount_paid');

    if (!amountDueElement || !amountPaidInput) {
        return;
    }

    const changeBox = document.createElement('div');
    changeBox.className = 'change-calculator-box mt-3 d-flex justify-content-between align-items-center';
    changeBox.innerHTML =
        '<div>' +
        '<span class="small fw-semibold text-muted d-block">Monnaie à rendre au conducteur :</span>' +
        '<span class="fs-5 fw-bold text-navy" id="changeAmountDisplay">0 BIF</span>' +
        '</div>' +
        '<div id="changeStatusBadge">' +
        '<span class="bjm-badge bjm-badge-muted">En attente</span>' +
        '</div>';
    amountPaidInput.parentElement.parentElement.appendChild(changeBox);

    /**
     * Recalcule le reliquat ou le rendu de monnaie à partir du montant dû courant.
     */
    function updateChange() {
        const amountDue = parseFloat(amountDueElement.getAttribute('data-amount-due')) || 0;
        const paid = parseFloat(amountPaidInput.value) || 0;
        const diff = paid - amountDue;
        const display = document.getElementById('changeAmountDisplay');
        const badge = document.getElementById('changeStatusBadge');

        if (!display || !badge) {
            return;
        }

        if (paid <= 0 && amountDue > 0) {
            display.innerText = '0 BIF';
            badge.innerHTML = '<span class="bjm-badge bjm-badge-muted">En attente</span>';
        } else if (diff < 0) {
            display.innerText = 'Reste dû : ' + Math.abs(diff).toLocaleString('fr-FR') + ' BIF';
            badge.innerHTML = '<span class="bjm-badge bjm-badge-alert"><i class="fa-solid fa-triangle-exclamation"></i> Montant insuffisant</span>';
        } else if (diff === 0) {
            display.innerText = 'Compte exact (0 BIF)';
            badge.innerHTML = '<span class="bjm-badge bjm-badge-solid"><i class="fa-solid fa-circle-check"></i> Compte exact</span>';
        } else {
            display.innerText = '+ ' + diff.toLocaleString('fr-FR') + ' BIF';
            badge.innerHTML = '<span class="bjm-badge bjm-badge-outline"><i class="fa-solid fa-coins"></i> À rendre</span>';
        }
    }

    amountPaidInput.addEventListener('input', updateChange);
    document.addEventListener('bjmBillingUpdated', updateChange);
    updateChange();
}

/**
 * Complète automatiquement les attributs data-label des cellules pour l'affichage mobile en cartes.
 */
function initMobileTableLabels() {
    const mobileTables = document.querySelectorAll('.table-mobile-cards');
    mobileTables.forEach(function (table) {
        const headers = Array.from(table.querySelectorAll('thead th')).map(function (th) {
            return th.innerText.trim();
        });
        if (headers.length === 0) {
            return;
        }
        table.querySelectorAll('tbody tr').forEach(function (row) {
            row.querySelectorAll('td').forEach(function (cell, idx) {
                if (!cell.getAttribute('data-label') && headers[idx]) {
                    cell.setAttribute('data-label', headers[idx]);
                }
            });
        });
    });
}

/**
 * Active les boutons d'affichage / masquage de mot de passe accessibles.
 */
function initPasswordToggles() {
    const toggleButtons = document.querySelectorAll('[data-toggle-password]');
    toggleButtons.forEach(function (btn) {
        btn.addEventListener('click', function () {
            const targetId = btn.getAttribute('data-toggle-password');
            const input = document.getElementById(targetId);
            if (!input) {
                return;
            }
            const isHidden = input.type === 'password';
            input.type = isHidden ? 'text' : 'password';
            btn.setAttribute('aria-pressed', isHidden ? 'true' : 'false');
            btn.setAttribute('aria-label', isHidden ? 'Masquer le mot de passe' : 'Afficher le mot de passe');

            const icon = btn.querySelector('i');
            if (icon) {
                icon.className = isHidden ? 'fa-solid fa-eye-slash' : 'fa-solid fa-eye';
            }
        });
    });
}

/**
 * Affiche un état de chargement lors de la soumission des formulaires pour éviter les doubles envois.
 */
function initFormSubmitLoading() {
    document.querySelectorAll('form[method="post"]').forEach(function (form) {
        form.addEventListener('submit', function () {
            const submitBtn = form.querySelector('button[type="submit"]:not([data-no-loading])');
            if (!submitBtn || submitBtn.disabled) {
                return;
            }
            if (typeof form.checkValidity === 'function' && !form.hasAttribute('novalidate') && !form.checkValidity()) {
                return;
            }
            submitBtn.disabled = true;
            submitBtn.innerHTML =
                '<span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>' +
                'Traitement en cours...';
        });
    });
}
