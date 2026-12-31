{
  description = "Parametric 3D CAD environment for Musashi LAL-315 sensor light beam bracket";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixpkgs-unstable";
  };

  outputs = { self, nixpkgs }:
    let
      systems = [ "aarch64-darwin" "x86_64-darwin" "x86_64-linux" "aarch64-linux" ];
      forAllSystems = nixpkgs.lib.genAttrs systems;
    in
    {
      devShells = forAllSystems (system:
        let
          pkgs = nixpkgs.legacyPackages.${system};
        in
        {
          default = pkgs.mkShell {
            packages = with pkgs; [
              python312
              uv
            ];

            env = {
              UV_PYTHON = "${pkgs.python312}/bin/python3";
              UV_PYTHON_DOWNLOADS = "never";
            };
          };
        });
    };
}
