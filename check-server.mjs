import http from "http";
import fs from "fs";
import path from "path";

const __dirname = path.dirname(new URL(import.meta.url).pathname);

function check(port) {
  return new Promise((resolve) => {
    const req = http.get({ host: "localhost", port, timeout: 3000 }, (res) => {
      resolve({ port, status: res.statusCode });
      res.resume();
    });
    req.on("error", () => resolve({ port, status: null }));
    req.on("timeout", () => {
      req.destroy();
      resolve({ port, status: null });
    });
  });
}

const ports = [3000, 5173, 1420, 8080, 3001, 4173];
const results = [];
for (const p of ports) {
  results.push(await check(p));
}
const outputPath = path.join(__dirname, "server_check_result.txt");
fs.writeFileSync(outputPath, JSON.stringify(results, null, 2), "utf8");
console.log("done", JSON.stringify(results));