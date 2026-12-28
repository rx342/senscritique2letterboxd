{
  source ? import ./npins,
  system ? builtins.currentSystem,
  pkgs ? import source.nixpkgs {
    overlays = [ ];
    config = { };
    inherit system;
  },
}:

{
  shell = pkgs.mkShellNoCC {
    packages = with pkgs; [
      uv
    ];
  };

  ci = pkgs.mkShellNoCC {
    packages = with pkgs; [
      nixfmt-tree
    ];
  };
}
