import { Link } from 'react-router'
import { Logo } from './Logo'
import { ENLACES } from './Nav'
import { CONTACTO } from '../lib/contacto'
import { MODO_DEMO } from '../lib/api'

export function Footer() {
  return (
    <footer className="mt-28 border-t hairline">
      <div className="mx-auto grid max-w-6xl gap-10 px-5 py-14 md:grid-cols-[1.4fr_1fr_1fr]">
        <div>
          <Logo size={34} />
          <p className="mt-4 max-w-sm text-mute">
            Arreglo ordenadores lentos y les pongo Linux. Taller en La Rinconada (Sevilla); recojo en la zona y el resto de la península va por mensajería.
          </p>
        </div>
        <div>
          <p className="mb-3 font-bold">Secciones</p>
          <ul className="grid gap-1.5">
            {[{ to: '/', label: 'Inicio' }, ...ENLACES, { to: '/recogida', label: 'Pedir recogida' }, { to: '/seguimiento', label: 'Seguimiento' }].map((e) => (
              <li key={e.to}><Link className="text-bone/75 hover:text-phos" to={e.to}>{e.label}</Link></li>
            ))}
          </ul>
        </div>
        <div>
          <p className="mb-3 font-bold">Contacto</p>
          <ul className="grid gap-1.5 text-bone/75">
            <li><a className="hover:text-phos" href={`tel:${CONTACTO.telefonoLink}`}>{CONTACTO.telefono}</a></li>
            <li><a className="hover:text-phos" href={`mailto:${CONTACTO.email}`}>{CONTACTO.email}</a></li>
            <li>{CONTACTO.direccion}</li>
            <li>{CONTACTO.horario}</li>
          </ul>
        </div>
      </div>
      <div className="border-t hairline">
        <div className="mx-auto flex max-w-6xl flex-col gap-1.5 px-5 py-5 text-sm text-mute md:flex-row md:justify-between">
          <p>© {new Date().getFullYear()} Reboot, nombre comercial de un autónomo.</p>
          <p>
            Proyecto de clase (IPE, 2º DAW, CEI Sevilla). Teléfono y correo inventados.
            {MODO_DEMO && ' Web en modo demo: los pedidos se guardan solo en tu navegador.'} Códigos postales de GeoNames (CC BY 4.0).
          </p>
        </div>
      </div>
    </footer>
  )
}
