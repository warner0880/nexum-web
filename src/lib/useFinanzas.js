import { useCallback, useEffect, useState } from 'react'
import { supabase } from './supabase'
import { useAuth } from './AuthContext'
import { toISODate } from './finanzasUtils'

const RANGE_DAYS = 90

export function useFinanzas() {
  const { user } = useAuth()
  const [ingresos, setIngresos] = useState([])
  const [gastos, setGastos] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const fetchAll = useCallback(async () => {
    if (!user) return
    setLoading(true)
    setError(null)

    const since = new Date()
    since.setDate(since.getDate() - RANGE_DAYS)
    const sinceISO = toISODate(since)

    const [ingRes, gasRes] = await Promise.all([
      supabase
        .from('conductor_ingresos')
        .select('*')
        .eq('user_id', user.id)
        .gte('fecha', sinceISO)
        .order('fecha', { ascending: false }),
      supabase
        .from('conductor_gastos')
        .select('*')
        .eq('user_id', user.id)
        .gte('fecha', sinceISO)
        .order('fecha', { ascending: false }),
    ])

    if (ingRes.error) setError(ingRes.error.message)
    else setIngresos(ingRes.data)

    if (gasRes.error) setError((prev) => prev || gasRes.error.message)
    else setGastos(gasRes.data)

    setLoading(false)
  }, [user])

  useEffect(() => {
    fetchAll()
  }, [fetchAll])

  const addIngreso = async ({ fecha, plataforma, monto, nota }) => {
    const { error: err } = await supabase
      .from('conductor_ingresos')
      .insert({ user_id: user.id, fecha, plataforma, monto, nota: nota || null })
    if (err) throw err
    await fetchAll()
  }

  const addGasto = async ({ fecha, categoria, monto, nota }) => {
    const { error: err } = await supabase
      .from('conductor_gastos')
      .insert({ user_id: user.id, fecha, categoria, monto, nota: nota || null })
    if (err) throw err
    await fetchAll()
  }

  const deleteIngreso = async (id) => {
    const { error: err } = await supabase.from('conductor_ingresos').delete().eq('id', id)
    if (err) throw err
    setIngresos((prev) => prev.filter((r) => r.id !== id))
  }

  const deleteGasto = async (id) => {
    const { error: err } = await supabase.from('conductor_gastos').delete().eq('id', id)
    if (err) throw err
    setGastos((prev) => prev.filter((r) => r.id !== id))
  }

  return { ingresos, gastos, loading, error, addIngreso, addGasto, deleteIngreso, deleteGasto, refresh: fetchAll }
}
