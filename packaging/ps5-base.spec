Name:           ps5-base
Version:        @VERSION@
Release:        1%{?dist}
Summary:        Common base for PS5 Fedora apps (demo application)
License:        GPL-3.0-or-later
URL:            https://github.com/nexgen999/PS5-Fedora_base-app-sample
Source0:        %{name}-%{version}.tar.gz
BuildArch:      noarch

Requires:       python3
Requires:       python3-gobject
Requires:       gtk4
Requires:       libadwaita
Requires:       xdg-utils
Requires:       desktop-file-utils

%description
Common base for the future PS5 Fedora applications: GTK 4 / Libadwaita
interface, home page with three tabs, integrated terminal, updates, JSON
translations, web control page on the local network, image viewer,
download manager and uninstall button. This package is also the demo app.

%prep
%autosetup

%build
# Python : rien à compiler.

%install
install -d %{buildroot}%{_datadir}/%{name}
cp -a app/. %{buildroot}%{_datadir}/%{name}/
find %{buildroot}%{_datadir}/%{name} -name "__pycache__" -type d -prune -exec rm -rf {} + 2>/dev/null || true
find %{buildroot}%{_datadir}/%{name} -name "*.pyc" -delete 2>/dev/null || true
rm -f %{buildroot}%{_datadir}/%{name}/install.sh
for name in CHANGELOG.md CHANGELOG_en.md; do
    if [ -f "$name" ]; then
        install -m 0644 "$name" %{buildroot}%{_datadir}/%{name}/"$name"
    fi
done
install -Dm0644 LICENSE %{buildroot}%{_datadir}/licenses/%{name}/LICENSE
install -d %{buildroot}%{_datadir}/applications
sed "s|^Exec=.*|Exec=%{_bindir}/ps5-base %U|" app/ps5-base.desktop \
    > %{buildroot}%{_datadir}/applications/ps5-base.desktop
install -Dm0755 app/ps5-base %{buildroot}%{_bindir}/ps5-base
rm -f %{buildroot}%{_datadir}/%{name}/ps5-base
for size in 48 64 128 256 512; do
    install -Dm0644 "app/icons/${size}/ps5-base.png" \
        "%{buildroot}%{_datadir}/icons/hicolor/${size}x${size}/apps/ps5-base.png"
done
install -Dm0644 app/icons/ps5-base.svg \
    %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/ps5-base.svg

%check
appstream-util validate-relax --nonet %{buildroot}%{_datadir}/applications/ps5-base.desktop 2>/dev/null || true
desktop-file-validate %{buildroot}%{_datadir}/applications/ps5-base.desktop || true

%files
%{_bindir}/ps5-base
%{_datadir}/%{name}
%{_datadir}/applications/ps5-base.desktop
%{_datadir}/icons/hicolor/*/apps/ps5-base.*
%license %{_datadir}/licenses/%{name}/LICENSE

%changelog
* Fri Dec 25 2026 PS5 Fedora <https://github.com/nexgen999> - @VERSION@-1
- First build of the base and of the demo application.
