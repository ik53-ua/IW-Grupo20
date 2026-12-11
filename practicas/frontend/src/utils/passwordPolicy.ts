export interface PasswordCheck {
  id: string
  label: string
  passed: boolean
}

export interface PasswordEvaluation {
  checks: PasswordCheck[]
  isValid: boolean
  score: number
}

const WEAK_WORDS = ['password', 'contraseña', 'contrasena', 'qwerty', 'admin', 'welcome', 'iloveyou']
const SEQUENCES = [
  '0123456789',
  '9876543210',
  'abcdefghijklmnopqrstuvwxyz',
  'zyxwvutsrqponmlkjihgfedcba',
]

function hasSequentialRun(password: string): boolean {
  const lowered = password.toLowerCase()
  return SEQUENCES.some((sequence) => {
    for (let start = 0; start <= sequence.length - 4; start += 1) {
      if (lowered.includes(sequence.slice(start, start + 4))) return true
    }
    return false
  })
}

export function findWeakPasswordReason(password: string): string | null {
  const lowered = password.toLowerCase()

  if (WEAK_WORDS.some((word) => lowered.includes(word))) {
    return 'Evita palabras comunes como «password», «admin» o «qwerty».'
  }
  if (hasSequentialRun(password)) {
    return 'Evita secuencias consecutivas como «1234» o «abcd».'
  }
  if (/(.)\1{3,}/.test(password)) {
    return 'Evita repetir el mismo carácter cuatro veces o más.'
  }
  return null
}

/**
 * Evalúa la contraseña con la misma política que valida el backend.
 * Se usa para mostrar la lista de requisitos en tiempo real.
 */
export function evaluatePassword(password: string): PasswordEvaluation {
  const weakReason = findWeakPasswordReason(password)

  const checks: PasswordCheck[] = [
    {
      id: 'length',
      label: `Mínimo 8 caracteres (${password.length}/8)`,
      passed: password.length >= 8,
    },
    {
      id: 'uppercase',
      label: 'Al menos una mayúscula',
      passed: /[A-Z]/.test(password),
    },
    {
      id: 'number',
      label: 'Al menos un número',
      passed: /[0-9]/.test(password),
    },
    {
      id: 'special',
      label: 'Al menos un carácter especial',
      passed: /[^A-Za-z0-9]/.test(password),
    },
    {
      id: 'weak',
      label: weakReason ?? 'Sin secuencias fáciles (1234, abcd, aaaa)',
      passed: weakReason === null,
    },
  ]

  return {
    checks,
    isValid: checks.every((check) => check.passed),
    score: checks.filter((check) => check.passed).length,
  }
}
