# TypeScript API Reference

The API reference for the TypeScript SDK is generated from the source of the packages in [`packages/sdk`](https://github.com/Decentral-America/DecentralChain/tree/main/packages/sdk) of the DecentralChain monorepo. It lists the exported classes, functions, interfaces, types, enums and variables of each package, with the descriptions written in the code.

Use it to look up a signature or an option name. To learn how to install and use the SDK, start with {doc}`TypeScript SDK <sdk/01_typescript>` and the {doc}`How-To Guides <03_how-to-guides>`.

```{note}
The reference is not hosted as a website. You build it from the monorepo, or download the copy that the monorepo's CI builds.
```

## Build it locally

You need Git, Node.js 24.17 or later and [pnpm](https://pnpm.io/). The repository's `package.json` names the pnpm version to use.

```bash
git clone https://github.com/Decentral-America/DecentralChain.git
cd DecentralChain
pnpm install --frozen-lockfile
pnpm docs:api
```

The command writes a static HTML site to `docs-api/`, which Git ignores. Open `docs-api/index.html` in a browser.

You don't have to build the SDK packages first, and you don't need the Rust toolchain: the generator reads the TypeScript sources.

## Download the CI build

The `API reference` workflow (`.github/workflows/api-docs.yml`) in the monorepo runs `pnpm docs:api` on pull requests and on pushes to `main` that change the SDK sources or the generator's configuration. It can also be started by hand. Each run attaches the generated site as an artifact named `sdk-api-reference`, which GitHub keeps for 30 days. Downloading a workflow artifact requires a GitHub account.

## Find your way around

Each module in the reference is named after a package folder. For example, `transactions_src` documents `@decentralchain/transactions`, and `node-api_src` documents the sources of the node REST client.

| Folder in `packages/sdk` | What it covers |
|---|---|
| `transactions` | Building, signing and broadcasting transactions |
| `node-api` | The node REST client (installed from npm as `@decentralchain/node-api-js`, the name these docs pin) |
| `node-api-grpc` | The node gRPC client |
| `data-service-client` | The data service client; see {doc}`Data Service API <06_data-service-api>` |
| `signer`, `cubensis-connect-provider`, `signature-adapter` | Signing in a user's wallet; see {doc}`Wallet Integration <04_wallet-integration>` |
| `ledger` | Ledger hardware wallets |
| `ts-lib-crypto`, `crypto` | Keys, addresses, hashing and signatures |
| `marshall`, `protobuf-schemas` | Binary serialization |
| `types`, `data-entities`, `money-like-to-node` | Shared types and amount objects |
| `bignumber`, `parse-json-bignumber` | Large number handling |
| `amm`, `oracle-data`, `assets-pairs-order`, `browser-bus`, `cubensis-connect-types` | Other helpers and type definitions |

## Report a gap

If a description is missing or wrong, fix the doc comment in the package source and open a pull request in the monorepo. The next build picks it up; see {doc}`Contributing <../06_contributing>`.

## Match the reference to your version

The reference describes the source of the commit it was built from, which can be ahead of the packages on npm. Some packages in the table above may also have no npm release. Check the version table on the {doc}`TypeScript SDK <sdk/01_typescript>` page, and build the reference from the commit or release tag that matches the version you installed.

## Limits

* Many exports have no description yet, so you see only their signature.
* The generator does not type-check the sources. The monorepo's own CI does that. Types that come from build output, such as the WebAssembly bindings of `crypto`, are not resolved.
* Module names in the reference are not import paths. Import from the package name that the {doc}`TypeScript SDK <sdk/01_typescript>` page lists for the version you installed.
