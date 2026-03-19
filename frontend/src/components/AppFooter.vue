<template>
  <footer class="mt-auto text-gray-400 bg-gray-900">
    <div class="px-4 py-10 mx-auto max-w-7xl sm:px-6 lg:px-8">
      <div class="grid grid-cols-1 gap-8 mb-8 md:grid-cols-3">
        <div>
          <div class="flex items-center gap-2 mb-3">
            <div class="flex items-center justify-center w-8 h-8 rounded-lg bg-brand-600">
              <span class="text-xs font-black text-white">BS</span>
            </div>
            <span class="font-bold text-white">BlackSkin ML</span>
          </div>
          <p class="text-sm leading-relaxed">
            ML-powered makeup ingredient safety prediction tailored for
            Black skin (Fitzpatrick IV–VI). Final Year Project, Afe Babalola University
          </p>
        </div>
        <div>
          <h4 class="mb-3 text-sm font-semibold text-white">Data Sources</h4>
          <ul class="text-sm space-y-1.5">
            <li>EWG Skin Deep Database</li>
            <li>CosIng (EU Cosmetics)</li>
            <li>CIR Safety Assessments</li>
            <li>NICEATM / NTP Patch Tests</li>
            <li>RDKit Molecular Descriptors</li>
          </ul>
        </div>
        <div>
          <h4 class="mb-3 text-sm font-semibold text-white">Disclaimer</h4>
          <p class="text-sm leading-relaxed">
            This system is for <strong class="text-gray-300">informational purposes only</strong> and
            does not substitute for professional dermatological advice or medical testing.
            Always consult a dermatologist for personal skin concerns.
          </p>
        </div>
      </div>
      <div class="flex flex-col items-center justify-between gap-2 pt-6 text-xs border-t border-gray-800 sm:flex-row">
        <span>© 2025 Nwagbo Chukwukanyima Peace — Federal Polytechnic</span>
        <span>Supervisor: Dr. Adebusola Tope-Oke</span>
      </div>
    </div>
  </footer>
</template>
