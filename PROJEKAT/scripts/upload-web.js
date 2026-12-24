// Sends every file in web/ to the website's S3 bucket and prints the address of the page.
// Run it with: ./bin/npm run upload

import { execSync } from "node:child_process";
import { readdir, readFile } from "node:fs/promises";
import { S3Client, PutObjectCommand } from "@aws-sdk/client-s3";

const BUCKET = "ev-chargers-web-local";
const CONTENT_TYPES = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css" };

// MiniStack only understands the bucket name in the path, not in the host name.
const s3 = new S3Client({ forcePathStyle: true });

for (const file of await readdir("web")) {
  const extension = file.slice(file.lastIndexOf("."));

  await s3.send(
    new PutObjectCommand({
      Bucket: BUCKET,
      Key: file,
      Body: await readFile(`web/${file}`),
      ContentType: CONTENT_TYPES[extension] ?? "application/octet-stream",
    }),
  );

  console.log("Uploaded", file);
}

// npm run url prints "GET http://<id>.execute-api.localhost:4566/chargers". The page needs only the part before /chargers.
const info = execSync("npm run --silent url", { encoding: "utf-8" });
const apiUrl = info.match(/http:\/\/[^\s/]+/)?.[0];
if (!apiUrl) {
  throw new Error("The API's URL was not found. Run the deploy first: ./bin/npm run deploy");
}
console.log(`Open http://${BUCKET}.s3-website.localhost:4566/index.html?api=${apiUrl}`);
