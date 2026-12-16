const databaseName = "arda-explore-postcards";
const storeName = "pins";

async function openDatabase() {
  return new Promise((resolve, reject) => {
    const request = indexedDB.open(databaseName, 1);
    request.onupgradeneeded = () => request.result.createObjectStore(storeName, {keyPath:"id"});
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
  });
}

async function transact(mode, operation) {
  const database = await openDatabase();
  try {
    return await new Promise((resolve, reject) => {
      const transaction = database.transaction(storeName, mode);
      const request = operation(transaction.objectStore(storeName));
      transaction.oncomplete = () => resolve(request.result);
      transaction.onabort = () => reject(transaction.error ?? request.error);
    });
  } finally {
    database.close();
  }
}

export function pinPostcard(card) {
  return transact("readwrite", store => store.put(card));
}

export function readPinnedPostcards() {
  return transact("readonly", store => store.getAll());
}

export function removePinnedPostcard(id) {
  return transact("readwrite", store => store.delete(id));
}
