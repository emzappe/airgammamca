from gammalab import main
from gammalab.backend import Monitor
from gammalab.backend import PlotHistogram
from gammalab.backend import CountPlot
from gammalab.backend import PulsePlot
from gammalab.acquisition import SoundCard
from gammalab.analysis import histogram
from gammalab.backend import SaveRaw
from gammalab.transform import DownSampleMaxed, Scale
from gammalab.analysis import PulseDetection
from gammalab.analysis import Count
from gammalab.analysis import AggregateHistogram
from gammalab.backend import SoundCardPlay, PlotHistogram
import nicegui
from nicegui import ui
import multiprocessing
multiprocessing.set_start_method("spawn", force=True)
import matplotlib
matplotlib.use('TkAgg')
import asyncio
import time
from scipy.signal import find_peaks
from scipy.stats import gaussian_kde
from scipy import integrate
from scipy.special import ndtri, gammaln
import corner
import matplotlib.pyplot as plt
import numpy as np
from pygammaspec.spectrum import GammaSpectrum, Calibration
from pygammaspec.visualization import plot_spectrum
from pygammaspec.analysis import peak_search
N_CHANNELS = 2000
BIN_MIN = 0
BIN_MAX = 10000  # Or the appropriate max for your device/data!
BINS = np.linspace(BIN_MIN, BIN_MAX, N_CHANNELS + 1)
class moniter:

    def background():
    
       source = SoundCard()
       save = SaveRaw("background.raw") 
       source.plugs_into(save)
       main(60)
       data = np.fromfile('background.raw', dtype=np.int16)
       hist, bin_edges = np.histogram(data, bins=BINS)
       np.savetxt('background.txt', 
                  np.column_stack((bin_edges[:-1], hist)), 
                  header='bin_left_edge count', 
                  fmt='%s')
       background = GammaSpectrum.from_PRA_histogram('background.txt', 60)
       print(f"Acquisition time: {background.acquisition_time} s")
       print(f"Total activity of the sample: {background.total_activity:.2f} cps")
       print("\nChannels:")
       print(background.channels)
       print("\nCounts:")
       print(background.counts)
       plot_spectrum(background, ylog=True)
    def spec():
        
       source = SoundCard()
       save = SaveRaw("histogram.raw") 
       source.plugs_into(save)
       main(20)
       data = np.fromfile('histogram.raw', dtype=np.int16)
       hist, bin_edges = np.histogram(data, bins=2000)
       np.savetxt('histogram.txt', 
                  np.column_stack((bin_edges[:-1], hist)), 
                  header='bin_left_edge count', 
                  fmt='%s')
       sample = GammaSpectrum.from_PRA_histogram("histogram.txt", 60)

       plot_spectrum(sample, ylog=True)



    def spectogram():
        
        source=SoundCard()
        monitor=Monitor(vmin=-0.01,vmax=0.1)
        downsample=DownSampleMaxed(factor=8)
        detect=PulseDetection(threshold=0.003)
        count=Count()
        playback=SoundCardPlay()
        calibrate=Scale(scale=5400.)
        histogram=AggregateHistogram(nchannels=5000, vmax=5400)
        plothistogram=PlotHistogram(xmin=0, xmax=2000,log=False)
        save=SaveRaw("histogram.raw")
        source.plugs_into(save)

        source.plugs_into(playback)
        source.plugs_into(detect)    
        detect.plugs_into(count)
        detect.plugs_into(calibrate)
        calibrate.plugs_into(histogram)
        histogram.plugs_into(plothistogram)
        
        source.plugs_into(downsample)
        downsample.plugs_into(monitor)
        main(60)
        data = np.fromfile('histogram.raw', dtype=np.int16)
        hist, bin_edges = np.histogram(data, bins=BINS)
        np.savetxt('histogram.txt', 
                   np.column_stack((bin_edges[:-1], hist)), 
                   header='bin_left_edge count', 
                   fmt='%s')







    
    def spectrum():
       
        background = GammaSpectrum.from_PRA_histogram('background.txt', 60)
        spectrum = GammaSpectrum.from_PRA_histogram('histogram.txt', 60)
        print("Foreground bin edges:", np.loadtxt('histogram.txt')[:,0])
        print("Background bin edges:", np.loadtxt('background.txt')[:,0])
        plot_spectrum(spectrum, background, chrange=(0, 30))
        peaks = peak_search(spectrum, prominence=0.001)
        
        for i, (channel, counts, energy) in peaks.items():
            print(f"{i}: {energy:.2f} keV \t{counts:.2e} cps\t\t(channel: {channel:.2f})")
class image:
    def button():
        exit()







ui.button('start', on_click=lambda: moniter.spec()) 
img = ui.image('/home/elijah-zappe/histogram.png').classes('w-140 h-100 absolute-top-right').props('fit=scale-up')
ui.button('image reload', on_click= img.force_reload)
ui.button('shutdown', on_click=lambda: image.button())
ui.button('spectrum', on_click=lambda: moniter.spectrum())
ui.button('background', on_click=lambda: moniter.background())



ui.run()


