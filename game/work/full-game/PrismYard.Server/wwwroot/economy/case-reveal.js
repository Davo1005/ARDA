import { createCaseRevealView } from '../assets/economy/case-art/reveal-view.js';

export function connectCaseReveal(panel) {
    const view = createCaseRevealView(panel);
    return {
        showReceipt(receipt, catalog, items, slot, animate = false) {
            const skin = catalog.skins.find(entry => entry.id === receipt.skinId);
            const item = items.find(entry => entry.id === receipt.itemId);
            return view.show({ receipt, item, skin }, { slot, animate });
        },
        setPreviewSlot: view.setPreviewSlot
    };
}
